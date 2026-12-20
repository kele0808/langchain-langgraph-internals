"""Count first execution and normal resumption separately on Python 3.12."""
import argparse
import json
from pathlib import Path
import runpy
import sys
import sysconfig
import threading

ROOT = Path(__file__).resolve().parents[1]


def trace(targets, run):
    """Return counts in order of first execution, across interpreter threads."""
    monitoring = sys.monitoring
    events = monitoring.events
    tool = monitoring.PROFILER_ID
    counts = {}
    lock = threading.Lock()

    def record(column):
        def observe(code, offset):
            key = (code.co_filename, code.co_qualname.replace(".<locals>.", "."))
            if key not in targets:
                return monitoring.DISABLE
            with lock:
                counts.setdefault(key, [0, 0])[column] += 1
        return observe

    monitoring.use_tool_id(tool, "book-lab")
    try:
        monitoring.register_callback(tool, events.PY_START, record(0))
        monitoring.register_callback(tool, events.PY_RESUME, record(1))
        monitoring.set_events(tool, events.PY_START | events.PY_RESUME)
        run()
    finally:
        monitoring.set_events(tool, 0)
        monitoring.register_callback(tool, events.PY_START, None)
        monitoring.register_callback(tool, events.PY_RESUME, None)
        monitoring.free_tool_id(tool)
    return counts


def main():
    points = json.loads((ROOT / "scripts/points.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", choices=points)
    lab = parser.parse_args().lab
    site = Path(sysconfig.get_path("purelib"))
    targets = {(str(site / p["path"]), p["name"]): p["line"] for p in points[lab]}
    path = ROOT / "labs" / f"{lab}.py"
    counts = trace(targets, lambda: runpy.run_path(str(path), run_name="__main__"))
    if not counts:
        raise SystemExit("No matching calls. Check the virtual environment and versions.")
    for i, (key, (starts, resumes)) in enumerate(counts.items(), 1):
        location = f"{Path(key[0]).name}:{targets[key]}"
        print(f"  {i:02} {key[1]}  ({location})  starts={starts} resumes={resumes}")


if __name__ == "__main__":
    main()
