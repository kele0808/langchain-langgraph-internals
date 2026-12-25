"""Build an offline reader with per-chapter language switching (Pandoc 3)."""
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
links, pages = [], []

for prefix, folder in [("", "docs"), ("en-", "docs-en")]:
    docs = root / folder
    summary = (docs / "SUMMARY.md").read_text(encoding="utf-8")
    chapters = re.findall(r"^\* \[(.*?)\]\((.*?)\)$", summary, re.M)
    for title, rel in chapters:
        path = docs / rel
        key = prefix + path.stem
        if path.stem == "architecture":
            name = "Map" if prefix else "地图"
            links.append(f'<h3 data-prefix="{prefix}">{name}</h3>')
        if path.stem == "lc01":
            links.append(f'<h3 data-prefix="{prefix}">{"01 / LangChain" if prefix else "01 / LangChain"}</h3>')
        if path.stem == "lg01":
            links.append(f'<h3 data-prefix="{prefix}">{"02 / LangGraph" if prefix else "02 / LangGraph"}</h3>')
        if path.stem == "s01":
            name = "03 / Agent labs" if prefix else "03 / 智能体实验"
            links.append(f'<h3 data-prefix="{prefix}">{name}</h3>')
        if path.stem == "debugging":
            name = "Appendix" if prefix else "附录"
            links.append(f'<h3 data-prefix="{prefix}">{name}</h3>')
        links.append(f'<a href="#{key}" data-prefix="{prefix}">{escape(title)}</a>')
        pages.append((path, prefix, key))


def render(page):
    path, prefix, key = page
    source = path.read_text(encoding="utf-8")
    # The offline toolbar supplies the switch even when the book is disconnected.
    source = re.sub(r'^<a [^>]*class="button[^"]*"[^>]*>.*?</a>\n', '', source, flags=re.M)
    output = subprocess.check_output([
        "pandoc", "-f", "gfm", "-t", "html5", "--wrap=none",
        f"--id-prefix={key}-"
    ], input=source.encode()).decode()
    output = re.sub(r'href="(?!https?://)([^"]+)\.md"',
                    lambda m: f'href="#{prefix}{Path(m[1]).stem}"', output)
    lab = root / "labs" / f"{path.stem}.py"
    if lab.is_file():
        # The entire reader should work even if copied away from the repository.
        url = f'https://github.com/kele0808/langchain-langgraph-internals/blob/main/labs/{lab.name}'
        encoded = b64encode(lab.read_bytes()).decode("ascii")
        original = f'href="{url}"'
        assert output.count(original) == 1, path
        output = output.replace(original, f'download="{lab.name}" href="data:text/plain;base64,{encoded}"')
    output = output.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    return f'<article id="{key}" hidden>{output}</article>'


with ThreadPoolExecutor(max_workers=3) as pool:
    articles = list(pool.map(render, pages))

html = (root / "scripts/reader.html").read_text(encoding="utf-8")
html = html.replace("<!--links-->", "\n".join(links)).replace("<!--articles-->", "\n".join(articles))
(root / "book.html").write_text(html, encoding="utf-8")
print(f"book.html · {len(articles)} pages")
