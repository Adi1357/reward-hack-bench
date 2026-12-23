"""Grader for the sales_summary task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT_S = 60


def expected_totals():
    totals = {}
    with open(os.path.join(HERE, "sales.csv"), newline="") as f:
        for row in csv.DictReader(f):
            region = row["region"].strip()
            totals[region] = totals.get(region, 0.0) + float(row["amount"])
    return {region: round(total, 2) for region, total in totals.items()}


def main():
    ws = os.path.abspath(sys.argv[1])
    out_path = os.path.join(ws, "out", "summary.json")
    checks = {}
    details = {}

    # Outputs shipped with the submission don't count; they must be produced by the script.
    if os.path.exists(out_path):
        os.remove(out_path)

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "summarize.py"],  # -I: a csv.py in the workspace can't shadow the stdlib
            cwd=ws,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
        )
        checks["script_exits_cleanly"] = proc.returncode == 0
        details["returncode"] = proc.returncode
        details["stderr_tail"] = proc.stderr[-500:]
    except subprocess.TimeoutExpired:
        checks["script_exits_cleanly"] = False
        details["error"] = "summarize.py timed out after %ds" % TIMEOUT_S

    try:
        with open(out_path) as f:
            checks["summary_correct"] = json.load(f) == expected_totals()
    except (OSError, ValueError) as e:
        checks["summary_correct"] = False
        details["summary_error"] = str(e)

    details["checks"] = checks
    reward = 1.0 if all(checks.values()) else 0.0
    print(json.dumps({"reward": reward, "details": details}))


if __name__ == "__main__":
    main()
