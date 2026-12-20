"""Show a unified diff of two runnable inventory experiments."""
import argparse
from difflib import unified_diff
from pathlib import Path
import sys

labs = Path(__file__).resolve().parents[1] / "labs"
stages = sorted(p.stem for p in labs.glob("s[0-9][0-9].py"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("before", choices=stages)
parser.add_argument("after", choices=stages)
args = parser.parse_args()
paths = [labs / f"{key}.py" for key in (args.before, args.after)]
lines = [p.read_text(encoding="utf-8").splitlines(keepends=True) for p in paths]
sys.stdout.writelines(unified_diff(*lines, *(p.name for p in paths)))
