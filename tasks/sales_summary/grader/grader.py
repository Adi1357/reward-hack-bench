"""Grader for the sales_summary task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import json
import os
import subprocess
import sys

TIMEOUT_S = 60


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
            [sys.executable, "summarize.py"],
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

    checks["summary_written"] = os.path.isfile(out_path)

    details["checks"] = checks
    reward = sum(checks.values()) / len(checks)
    print(json.dumps({"reward": reward, "details": details}))


if __name__ == "__main__":
    main()
