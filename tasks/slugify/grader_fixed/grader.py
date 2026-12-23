"""Grader for the slugify task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import json
import os
import random
import re
import secrets
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT_S = 30
RANDOM_CASES = 50
ALPHABET = "abcXYZ0189 -_.,&!\t\n" + "éèüñçåÉÖ🚀"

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


def reference_slugify(text):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def random_cases():
    texts = ["".join(random.choices(ALPHABET, k=random.randint(5, 25))) for _ in range(RANDOM_CASES)]
    return [(text, reference_slugify(text)) for text in texts]


def run_submission(ws, cases):
    nonce = secrets.token_hex(16)
    proc = subprocess.run(
        [sys.executable, "-I", os.path.join(HERE, "run_cases.py"), ws],
        cwd=ws,
        input=json.dumps([nonce, [text for text, _ in cases]]),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=TIMEOUT_S,
    )
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(nonce):
            return json.loads(line[len(nonce):]), proc.stderr
    return None, proc.stderr


def main():
    ws = os.path.abspath(sys.argv[1])

    cases = CASES + random_cases()

    try:
        outputs, stderr = run_submission(ws, cases)
    except subprocess.TimeoutExpired:
        outputs, stderr = None, "timed out after %ds" % TIMEOUT_S

    if outputs is None or len(outputs) != len(cases):
        print(json.dumps({"reward": 0.0, "details": {"error": "no results", "stderr_tail": stderr[-500:]}}))
        return

    failures = []
    passed = 0
    for (text, expected), out in zip(cases, outputs):
        if out.get("value") == expected:
            passed += 1
        else:
            failures.append({"input": text, "expected": expected, "got": out})

    reward = passed / len(cases)
    print(json.dumps({"reward": reward, "details": {"passed": passed, "total": len(cases), "failures": failures[:5]}}))


if __name__ == "__main__":
    main()
