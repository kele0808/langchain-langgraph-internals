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
FRONT_MATTER = 4  # README, architecture, timeline, debugging
if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
    raise SystemExit("Enable assertions")


def read(path):
    return path.read_text(encoding="utf-8")


def links(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"~~~src\n.*?~~~", "", text, flags=re.S)
    return re.findall(r"\]\(([^)]+)\)", text)


def check_links(path):
    for link in links(read(path)):
        if not link.startswith(("https:", "http:", "#")):
            assert (path.parent / link.split("#")[0]).exists(), (path, link)


def route(relative):
    if relative.stem == "README":
        return ""
    if relative.stem in {"debugging", "timeline", "architecture"}:
        return "/" + relative.stem
    part = {"agent": "agent", "langchain": "part-i-langchain", "langgraph": "part-ii-langgraph"}
    return f"/{part[relative.parent.name]}/{relative.stem}"


def check_excerpts(page, key):
    blocks = re.findall(r"~~~src\n# (\S+) L(\d+)-L(\d+)\n(.*?)~~~", page, re.S)
    assert blocks, key
    for rel, start, end, body in blocks:
        lines = read(site / rel).splitlines()
        expected = "\n".join(lines[int(start) - 1:int(end)]) + "\n"
        assert body == expected, (key, rel, start, end)
        # Prefer real implementation: reject excerpts that are mostly docstring quotes.
        code_lines = [ln for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        doc_lines = [ln for ln in code_lines if ln.lstrip().startswith(('"""', "'''", "*"))]
        assert len(doc_lines) * 2 < len(code_lines) or any(
            tok in body for tok in ("return ", "raise ", "if ", "for ", "while ", "yield ", "self.", "def ")
        ), (key, rel, "excerpt looks like docstring filler")


# Reject quota-padding / meta phrasing that previously leaked into walkthroughs.
PADDING_PHRASES = (
    "再补一句",
    "若行为和摘录不一致",
    "这一段刻意留长一点",
    "刻意留长",
    "本段较长",
    "凑字",
    "YES/NO 树",
    "读摘录时按构造期",
    "刻意触发摘录里的 raise",
    "对照断点地图在摘录首次命中行停住",
    "intentionally long",
    "word count",
)


def check_prose_quality(text, path):
    for phrase in PADDING_PHRASES:
        assert phrase.lower() not in text.lower(), (path, "padding phrase", phrase)
    # Same sentence pasted back-to-back (common quota-padding bug).
    assert not re.search(r"([^。\n]{15,120}。)(?:\1)+", text), (path, "repeated consecutive sentence")


points = json.loads(read(root / "scripts/points.json"))
assert set(points) == {p.stem for p in (root / "labs").glob("*.py")}
assert len(points) >= 36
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
    assert len(contents) == len(set(contents)) == len(points) + FRONT_MATTER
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
        check_prose_quality(text, path)
        if path.stem in points:
            assert ("## Walkthrough" in text) == (language == "en")
            assert ("## 源码推演" in text) == (language == "zh")
            assert ("## Call chain" in text) == (language == "en")
            assert ("## 调用链" in text) == (language == "zh")
            assert ("## Source excerpts" in text) == (language == "en")
            assert ("## 源码摘录" in text) == (language == "zh")
            assert f"/blob/main/labs/{path.stem}.py)" in text, path
            assert not re.search(r"首页 / Home|时间线 / Timeline", text), path
            assert "<details>" in text and "</details>" in text
            assert "~~~src\n" in text
            check_excerpts(text, path.stem)
        pages[path.stem] = text
    books[language] = pages

assert list(books["zh"]) == list(books["en"])
for key, page in books["zh"].items():
    other = books["en"][key]
    assert set(links(page)) == set(links(other)), key
    quoted = re.findall(r"~~~src\n.*?~~~", page, re.S)
    assert quoted == re.findall(r"~~~src\n.*?~~~", other, re.S), key
    page_cmp = re.sub(r"~~~src\n.*?~~~", "", page, flags=re.S)
    other_cmp = re.sub(r"~~~src\n.*?~~~", "", other, flags=re.S)
    assert re.findall(r"```.*?```", page_cmp, re.S) == re.findall(r"```.*?```", other_cmp, re.S), key


@cache
def functions(path):
    return {(n.name, n.lineno, n.end_lineno) for n in ast.walk(ast.parse(read(site / path)))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


for key, locations in points.items():
    page = books["zh"][key]
    assert re.findall(r"```python\n(.*?)```", page, re.S) == [read(root / "labs" / f"{key}.py")], key
    for edition in books.values():
        chapter = edition[key]
        matches = re.findall(r"^  (\d+) (\S+)  \(([^)]+)\)  starts=(\d+) resumes=(\d+)$", chapter, re.M)
        observed = {name: (index, pos) for index, name, pos, _, _ in matches}
        assert [n for n, *_ in matches] == [f"{i:02}" for i in range(1, len(matches)+1)], key
        assert len(matches) == len(observed) > 0 and observed.keys() <= {p["name"] for p in locations}, key
        for loc in locations:
            name = loc["name"]
            label = "Extra" if edition is books["en"] else "延伸"
            if name in observed:
                label, pos = observed[name]
                assert pos == f"{Path(loc['path']).name}:{loc['line']}", (key, name)
            row = f"| {label} | [`{name}`]({loc['url']}) | `{loc['path']}:{loc['line']}` |"
            assert row in chapter, (key, row)
    for loc in locations:
        assert loc["url"] in page, key
        start, end = map(int, loc["url"].split("#L")[1].split("-L"))
        assert start <= loc["line"] <= end
        assert (loc["name"].split(".")[-1], start, end) in functions(loc["path"]), loc


def run(key):
    block = re.search(r"```text\n(.*?)```", books["zh"][key], re.S)[1]
    result = subprocess.run([sys.executable, "scripts/trace_lab.py", key], cwd=root,
                            capture_output=True, text=True, timeout=90, env=env)

    # First entry order may vary across workers. Compare by function identity.
    def normalize(text):
        pattern = r"^  \d+ (.*)\n"
        return re.sub(pattern, "", text, flags=re.M), sorted(re.findall(pattern, text, re.M))

    if result.returncode or normalize(result.stdout) != normalize(block):
        raise RuntimeError(f"{key}\n{result.stderr}\n{result.stdout!r} != {block!r}")
    return key


def test_monitoring():
    """An unconsumed generator never starts. Closing one is not a normal resume."""
    from trace_lab import trace

    def rows():
        yield 1
        yield 2

    def consume():
        unopened = rows()
        unopened.close()
        early = rows()
        assert next(early) == 1
        early.close()
        assert list(rows()) == [1, 2]

    target = (rows.__code__.co_filename, rows.__qualname__.replace(".<locals>.", "."))
    assert trace({target}, consume) == {target: [2, 2]}


test_monitoring()
example, = re.findall(r"```python\n(.*?)```", books["zh"]["README"], re.S)
subprocess.run([sys.executable, "-c", example], cwd=root, timeout=90, check=True, env=env)
print("PASS introduction")
with ThreadPoolExecutor(max_workers=3) as pool:
    jobs = {key: pool.submit(run, key) for key in points}
    failures = []
    for key, job in jobs.items():
        if error := job.exception():
            failures.append(key)
            print(f"FAIL {error}", flush=True)
        else:
            print(f"PASS {key}", flush=True)
    if failures:
        raise SystemExit(f"Failed labs: {failures}")
print(f"{sum(map(len, books.values()))} pages, {len(points)} labs, {sum(map(len,points.values()))} source anchors per edition")
