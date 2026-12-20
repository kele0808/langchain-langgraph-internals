"""Build a single offline reader with Python 3.12 and Pandoc 3."""
from html import escape
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
summary = (docs / "SUMMARY.md").read_text(encoding="utf-8")
chapters = re.findall(r"^\* \[(.*?)\]\((.*?)\)$", summary, re.M)
links = []
articles = []
for title, rel in chapters:
    path = docs / rel
    key = path.stem
    if key in ("s01", "lc01", "lg01"):
        heading = {"s01": "01  /  Timeline", "lc01": "02  /  LangChain", "lg01": "03  /  LangGraph"}[key]
        links.append("<h3>" + heading + "</h3>")
    label = escape(title).replace(" / ", "<small>")
    if "<small>" in label:
        label += "</small>"
    links.append(f'<a href="#{key}" data-id="{key}">{label}</a>')
    output = subprocess.check_output([
        "pandoc", "-f", "gfm", "-t", "html5", "--wrap=none",
        f"--id-prefix={key}-", str(path)
    ]).decode()
    output = re.sub(r'href="(?!https?://)([^"]+)\.md"',
                    lambda m: f'href="#{Path(m[1]).stem}"', output)
    output = output.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    articles.append(f'<article id="{key}" hidden>{output}</article>')

html = (root / "scripts/reader.html").read_text(encoding="utf-8")
html = html.replace("<!--links-->", "\n".join(links)).replace("<!--articles-->", "\n".join(articles))
(root / "book.html").write_text(html, encoding="utf-8")
print(f"book.html · {len(articles)} pages")
