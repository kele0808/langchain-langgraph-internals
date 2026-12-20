"""Print the first observed entry for each selected function in one lab."""
import json
from pathlib import Path
import runpy
import sys
import sysconfig
import threading

root = Path(__file__).resolve().parents[1]
points = json.loads((root / "scripts/points.json").read_text(encoding="utf-8"))
if len(sys.argv) != 2 or sys.argv[1] not in points:
    raise SystemExit("usage: python scripts/trace_lab.py lc01  # lc01..lc13, lg01..lg13")
lab = sys.argv[1]
site = Path(sysconfig.get_path("purelib"))
targets = {(str(site / p["path"]), p["name"]): p["line"] for p in points[lab]}
seen = set()
lock = threading.Lock()

def observe(frame, event, arg):
    if event != "call":
        return
    code = frame.f_code
    key = (code.co_filename, code.co_qualname.replace(".<locals>.", "."))
    if key in targets:
        with lock:
            if key not in seen:
                seen.add(key)
                print(f"  {len(seen):02d} {key[1]}  ({Path(key[0]).name}:{targets[key]})")

threading.setprofile(observe)
sys.setprofile(observe)
try:
    runpy.run_path(str(root / "labs" / f"{lab}.py"), run_name="__main__")
finally:
    sys.setprofile(None)
    threading.setprofile(None)
if not seen:
    raise SystemExit("No matching calls. Check the virtual environment and versions.")
