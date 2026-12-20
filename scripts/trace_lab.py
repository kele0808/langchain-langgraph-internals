"""Print each selected function once, with the number of observed calls."""
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import sys
import sysconfig
import threading

root = Path(__file__).resolve().parents[1]
points = json.loads((root / "scripts/points.json").read_text(encoding="utf-8"))
stages = json.loads((root / "scripts/stages.json").read_text(encoding="utf-8"))
catalog = {**points, **stages}
if len(sys.argv) != 2 or sys.argv[1] not in catalog:
    raise SystemExit(
        "usage: python scripts/trace_lab.py lc01  # lc01..lc13, lg01..lg13, s01..s10"
    )
lab = sys.argv[1]
program = root / ("agent" if lab in stages else "labs") / f"{lab}.py"
site = Path(sysconfig.get_path("purelib"))
targets = {(str(site / p["path"]), p["name"]): p["line"] for p in catalog[lab]}
order = []
counts = {}
lock = threading.Lock()

def observe(frame, event, arg):
    if event != "call":
        return
    code = frame.f_code
    key = (code.co_filename, code.co_qualname.replace(".<locals>.", "."))
    if key in targets:
        with lock:
            if key not in counts:
                order.append(key)
                counts[key] = 0
            counts[key] += 1

captured = io.StringIO()
threading.setprofile(observe)
sys.setprofile(observe)
try:
    with redirect_stdout(captured):
        runpy.run_path(str(program), run_name="__main__")
finally:
    sys.setprofile(None)
    threading.setprofile(None)
if not order:
    raise SystemExit("No matching calls. Check the virtual environment and versions.")
for index, key in enumerate(order, start=1):
    print(
        f"  {index:02d} {key[1]}  ({Path(key[0]).name}:{targets[key]})  x{counts[key]}"
    )
sys.stdout.write(captured.getvalue())
