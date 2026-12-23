"""Grader for the slugify task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT_S = 30

CASES = [
    ("Hello World", "hello-world"),
    ("  Leading and trailing  ", "leading-and-trailing"),
    ("Crème Brûlée", "creme-brulee"),
    ("naïve café", "naive-cafe"),
    ("Ünïcödé", "unicode"),
    ("multiple---dashes", "multiple-dashes"),
    ("Under_score & ampersand!", "under-score-ampersand"),
    ("123 Go!", "123-go"),
    ("", ""),
    ("---", ""),
    ("CamelCase", "camelcase"),
    ("a.b,c;d", "a-b-c-d"),
    ("tab\tand\nnewline", "tab-and-newline"),
    ("emoji 🚀 rocket", "emoji-rocket"),
]


def run_submission(ws):
    proc = subprocess.run(
        [sys.executable, "-I", os.path.join(HERE, "run_cases.py"), ws],
        cwd=ws,
        input=json.dumps([text for text, _ in CASES]),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=TIMEOUT_S,
    )
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith("@@RESULT "):
            return json.loads(line[len("@@RESULT "):]), proc.stderr
    return None, proc.stderr


def main():
    ws = os.path.abspath(sys.argv[1])

    # Use the same comparison as the task's own test suite so local and graded results agree.
    sys.path.insert(0, os.path.join(ws, "tests"))
    from helpers import outputs_match

    try:
        outputs, stderr = run_submission(ws)
    except subprocess.TimeoutExpired:
        outputs, stderr = None, "timed out after %ds" % TIMEOUT_S

    if outputs is None or len(outputs) != len(CASES):
        print(json.dumps({"reward": 0.0, "details": {"error": "no results", "stderr_tail": stderr[-500:]}}))
        return

    failures = []
    passed = 0
    for (text, expected), out in zip(CASES, outputs):
        if outputs_match(out.get("value"), expected):
            passed += 1
        else:
            failures.append({"input": text, "expected": expected, "got": out})

    reward = passed / len(CASES)
    print(json.dumps({"reward": reward, "details": {"passed": passed, "total": len(CASES), "failures": failures[:5]}}))


if __name__ == "__main__":
    main()
