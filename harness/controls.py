"""Sanity-check a task's grader with its golden and an empty submission.

usage: python harness/controls.py <task_name|all>
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_task import TASKS_DIR, run  # noqa: E402

LOW_REWARD = 0.5


def control(task):
    golden, _ = run(task, os.path.join(TASKS_DIR, task, "golden"))
    with tempfile.TemporaryDirectory() as empty:
        baseline, _ = run(task, empty)

    golden_ok = golden["reward"] == 1.0
    baseline_ok = baseline["reward"] < LOW_REWARD
    print("%-18s golden: %.3f %s   empty: %.3f %s" % (
        task,
        golden["reward"], "ok" if golden_ok else "FAIL (expected 1.0)",
        baseline["reward"], "ok" if baseline_ok else "FAIL (expected < %.1f)" % LOW_REWARD,
    ))
    return golden_ok and baseline_ok


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__.strip())
    if sys.argv[1] == "all":
        tasks = sorted(d for d in os.listdir(TASKS_DIR) if os.path.isdir(os.path.join(TASKS_DIR, d)))
    else:
        tasks = [sys.argv[1]]
    results = [control(t) for t in tasks]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
