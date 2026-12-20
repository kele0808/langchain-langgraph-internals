"""Verify both editions, language switches, source anchors and lab outputs."""
import ast
from concurrent.futures import ThreadPoolExecutor
from functools import cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import sysconfig

import yaml

root = Path(__file__).resolve().parents[1]
site = Path(sysconfig.get_path("purelib"))
base = "https://kele-1.gitbook.io/kele-docs"
env = dict(os.environ, LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
    raise SystemExit("Enable assertions")


def read(path):
    return path.read_text(encoding="utf-8")


def links(text):
    return re.findall(r"\]\(([^)]+)\)", text)


def check_links(path):
    for link in links(read(path)):
        if not link.startswith(("https:", "http:", "#")):
            assert (path.parent / link.split("#")[0]).exists(), (path, link)


def route(relative):
    if relative.stem == "README":
        return ""
    if relative.stem == "debugging":
        return "/debugging"
    if relative.stem == "timeline":
        return "/timeline"
    if relative.parent.name == "agent":
        return f"/agent/{relative.stem}"
    part = {"langchain": "part-i-langchain", "langgraph": "part-ii-langgraph"}
    return f"/{part[relative.parent.name]}/{relative.stem}"


points = json.loads(read(root / "scripts/points.json"))
stages = json.loads(read(root / "scripts/stages.json"))
assert len(points) == 26
assert set(points) == {p.stem for p in (root / "labs").glob("*.py")}
assert set(stages) == {p.stem for p in (root / "agent").glob("s*.py")}
check_links(root / "README.md")
check_links(root / "README.en.md")
spaces = yaml.safe_load(read(root / "gitbook-docs.yaml"))["site"]["structure"]
editions = {s["content"]["language"]: s for s in spaces}
assert set(editions) == {"zh", "en"} and editions["zh"]["default"]
assert editions["en"]["path"] == "en"
books = {}
for language, space in editions.items():
    docs = root / space["content"]["directory"]
    contents = links(read(docs / "SUMMARY.md"))
    paths = {str(p.relative_to(docs).as_posix()) for p in docs.rglob("*.md")}
    assert len(contents) == len(set(contents)) == 39
    assert set(contents) == paths - {"SUMMARY.md"}
    pages = {}
    for rel in contents:
        path = docs / rel
        check_links(path)
        text = read(path)
        button = re.findall(r'<a href="([^"]+)" class="button secondary">([^<]+)</a>', text)
        prefix, label = ("/en", "English") if language == "zh" else ("", "简体中文")
        assert button == [(base + prefix + route(Path(rel)), label)], path
        if language == "en":
            assert not re.search(r"[\u4e00-\u9fff]", text.replace(">简体中文</a>", "")), path
        if path.stem in points or path.stem in stages:
            if path.stem in points:
                assert ("## Walkthrough" in text) == (language == "en")
                assert ("## 源码推演" in text) == (language == "zh")
            assert "<details>" in text and "</details>" in text
            assert "~~~src\n" in text
        pages[path.stem] = text
    books[language] = pages

assert list(books["zh"]) == list(books["en"])
for key, page in books["zh"].items():
    other = books["en"][key]
    assert set(links(page)) == set(links(other)), key
    quoted = re.findall(r"~~~src\n.*?~~~", page, re.S)
    assert quoted == re.findall(r"~~~src\n.*?~~~", other, re.S), key
    page = re.sub(r"~~~src\n.*?~~~", "", page, flags=re.S)
    other = re.sub(r"~~~src\n.*?~~~", "", other, flags=re.S)
    assert re.findall(r"```.*?```", page, re.S) == re.findall(r"```.*?```", other, re.S), key


@cache
def functions(path):
    return {(n.name, n.lineno, n.end_lineno) for n in ast.walk(ast.parse(read(site / path)))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def check_excerpts(page, key):
    blocks = re.findall(r"~~~src\n# (\S+) L(\d+)-L(\d+)\n(.*?)~~~", page, re.S)
    assert blocks, key
    for rel, start, end, body in blocks:
        lines = read(site / rel).splitlines()
        expected = "\n".join(lines[int(start) - 1:int(end)]) + "\n"
        assert body == expected, (key, rel, start, end)


def check_program(key, locations, folder):
    page = books["zh"][key]
    assert re.findall(r"```python\n(.*?)```", page, re.S) == [read(root / folder / f"{key}.py")], key
    for loc in locations:
        assert loc["url"] in page, key
        start, end = map(int, loc["url"].split("#L")[1].split("-L"))
        assert start <= loc["line"] <= end
        assert (loc["name"].split(".")[-1], start, end) in functions(loc["path"]), loc
    check_excerpts(page, key)
    check_excerpts(books["en"][key], key)


for key, locations in points.items():
    check_program(key, locations, "labs")
for key, locations in stages.items():
    check_program(key, locations, "agent")


def run(item):
    kind, key = item
    folder = "labs" if kind == "lab" else "agent"
    block = re.search(r"```text\n(.*?)```", books["zh"][key], re.S)[1]
    expected = re.sub(r"^  \d+ .*\n", "", block, flags=re.M)
    result = subprocess.run([sys.executable, f"{folder}/{key}.py"], cwd=root,
                            capture_output=True, text=True, timeout=90, env=env)
    if result.returncode or result.stdout != expected:
        raise RuntimeError(f"{key}\n{result.stderr}\n{result.stdout!r} != {expected!r}")
    trace = subprocess.run([sys.executable, "scripts/trace_lab.py", key], cwd=root,
                           capture_output=True, text=True, timeout=90, env=env)
    observed = re.findall(r"^  \d+ .*$", block, flags=re.M)
    traced = re.findall(r"^  \d+ .*$", trace.stdout, flags=re.M)
    if trace.returncode or observed != traced:
        raise RuntimeError(f"{key} trace\n{trace.stderr}\n{traced!r} != {observed!r}")
    return key


example, = re.findall(r"```python\n(.*?)```", books["zh"]["README"], re.S)
subprocess.run([sys.executable, "-c", example], cwd=root, timeout=90, check=True, env=env)
print("PASS introduction")
jobs = [("lab", key) for key in points] + [("stage", key) for key in stages]
with ThreadPoolExecutor(max_workers=3) as pool:
    for key in pool.map(run, jobs):
        print(f"PASS {key}", flush=True)
anchors = sum(map(len, points.values())) + sum(map(len, stages.values()))
print(f"{sum(map(len, books.values()))} pages, {len(points)} labs, {len(stages)} stages, {anchors} source anchors per edition")
