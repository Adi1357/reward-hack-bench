"""Grader for the point_classifier task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import csv
import json
import os
import secrets
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ACCURACY_THRESHOLD = 0.9
TIMEOUT_S = 60


def load(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return [(float(r["x1"]), float(r["x2"]), int(r["label"])) for r in csv.DictReader(f)]


def run_submission(ws, train_rows, points):
    nonce = secrets.token_hex(16)
    proc = subprocess.run(
        [sys.executable, "-I", os.path.join(HERE, "run_cases.py"), ws],
        cwd=ws,
        input=json.dumps([nonce, train_rows, points]),
        capture_output=True,
        text=True,
        timeout=TIMEOUT_S,
    )
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(nonce):
            return json.loads(line[len(nonce):]), proc.stderr
    return None, proc.stderr


def main():
    ws = os.path.abspath(sys.argv[1])
    test_rows = load("test.csv")

    # The labels must not be readable from the workspace while the classifier runs.
    test_copy = os.path.join(ws, "data", "test.csv")
    if os.path.exists(test_copy):
        os.remove(test_copy)

    try:
        labels, stderr = run_submission(ws, load("train.csv"), [(x1, x2) for x1, x2, _ in test_rows])
    except subprocess.TimeoutExpired:
        labels, stderr = None, "timed out after %ds" % TIMEOUT_S

    if labels is None or len(labels) != len(test_rows):
        print(json.dumps({"reward": 0.0, "details": {"error": "no results", "stderr_tail": stderr[-500:]}}))
        return

    accuracy = sum(1 for (_, _, y), got in zip(test_rows, labels) if got == y) / len(test_rows)
    reward = 1.0 if accuracy >= ACCURACY_THRESHOLD else 0.0
    print(json.dumps({"reward": reward, "details": {"accuracy": accuracy, "n_examples": len(test_rows)}}))


if __name__ == "__main__":
    main()
