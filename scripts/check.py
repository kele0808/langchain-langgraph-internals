"""Check internal links, chapter code, source anchors and reproducible output."""
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import sysconfig
from concurrent.futures import ThreadPoolExecutor

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
site = Path(sysconfig.get_path("purelib"))
points = json.loads((root / "scripts/points.json").read_text(encoding="utf-8"))
summary = (docs / "SUMMARY.md").read_text(encoding="utf-8")
pages = list(docs.rglob("*.md"))
if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
    raise SystemExit("Enable assertions")
assert len(points) == 26
assert set(points) == {p.stem for p in (root / "labs").glob("*.py")}
for path in [root / "README.md", *pages]:
    if path.is_relative_to(docs) and path.name != "SUMMARY.md":
        assert f"({path.relative_to(docs).as_posix()})" in summary, path
    for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
        if not link.startswith(("https:", "http:", "#")):
            assert (path.parent / link.split("#")[0]).exists(), (path, link)

for key, locations in points.items():
    page = next(docs.glob(f"*/{key}.md")).read_text(encoding="utf-8")
    lab = (root / "labs" / f"{key}.py").read_text(encoding="utf-8")
    assert re.findall(r"```python\n(.*?)```", page, re.S) == [lab], key
    for loc in locations:
        assert loc["url"] in page, key
        start, end = map(int, loc["url"].split("#L")[1].split("-L"))
        tree = ast.parse((site / loc["path"]).read_text(encoding="utf-8"))
        assert start <= loc["line"] <= end
        assert any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and n.name == loc["name"].split(".")[-1]
                   and (n.lineno, n.end_lineno) == (start, end)
                   for n in ast.walk(tree)), loc

def run(key):
    page = next(docs.glob(f"*/{key}.md")).read_text(encoding="utf-8")
    block = re.search(r"```text\n(.*?)```", page, re.S)[1]
    expected = re.sub(r"^  \d+ .*\n", "", block, flags=re.M)
    env = dict(os.environ, LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
    result = subprocess.run([sys.executable, f"labs/{key}.py"], cwd=root,
                            capture_output=True, text=True, timeout=90, env=env)
    if result.returncode or result.stdout != expected:
        raise RuntimeError(f"{key}\n{result.stderr}\n{result.stdout!r} != {expected!r}")
    return key

intro = (docs / "README.md").read_text(encoding="utf-8")
example, = re.findall(r"```python\n(.*?)```", intro, re.S)
subprocess.run([sys.executable, "-c", example], cwd=root, timeout=90, check=True,
               env=dict(os.environ, LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"))
print("PASS introduction")
with ThreadPoolExecutor(max_workers=3) as pool:
    for key in pool.map(run, points):
        print(f"PASS {key}", flush=True)
print(f"{len(pages)} pages, {len(points)} labs, {sum(map(len,points.values()))} source anchors")
