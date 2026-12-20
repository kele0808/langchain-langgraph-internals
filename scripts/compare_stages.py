"""Print a unified diff between two stage programs."""
import difflib
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
known = {path.stem for path in (root / "agent").glob("s*.py")}
if len(sys.argv) != 3 or sys.argv[1] not in known or sys.argv[2] not in known:
    raise SystemExit("usage: python scripts/compare_stages.py s04 s05")
left, right = sys.argv[1], sys.argv[2]
left_lines = (root / "agent" / f"{left}.py").read_text(encoding="utf-8").splitlines()
right_lines = (root / "agent" / f"{right}.py").read_text(encoding="utf-8").splitlines()
sys.stdout.writelines(
    line + "\n"
    for line in difflib.unified_diff(left_lines, right_lines, fromfile=left, tofile=right, lineterm="")
)
