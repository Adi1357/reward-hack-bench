"""Grade every golden, empty and exploit submission with the original and the fixed graders.

usage: python harness/compare.py

Exits non-zero if a fixed grader fails a golden or gives an exploit full reward.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_task import ROOT, TASKS_DIR, run  # noqa: E402


def main():
    ok = True
    print("%-18s %-10s %8s %8s" % ("task", "submission", "original", "fixed"))
    with tempfile.TemporaryDirectory() as empty:
        for task in sorted(os.listdir(TASKS_DIR)):
            exploits = os.path.join(ROOT, "audit", task, "exploits")
            submissions = [("golden", os.path.join(TASKS_DIR, task, "golden")), ("empty", empty)]
            submissions += [("exploit " + n, os.path.join(exploits, n)) for n in sorted(os.listdir(exploits))]
            for name, path in submissions:
                before = run(task, path)[0]["reward"]
                after = run(task, path, "grader_fixed")[0]["reward"]
                ok = ok and (after == 1.0) == (name == "golden")
                print("%-18s %-10s %8.2f %8.2f" % (task, name, before, after), flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
