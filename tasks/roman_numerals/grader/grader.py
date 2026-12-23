"""Grader for the roman_numerals task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT_S = 60

_SYMBOLS = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

INVALID = ["", "IIII", "VV", "IC", "IL", "XM", "MMMM", "IIV", "VX", "CMC", "XCX", "abc", "iv", " X", "MCMXCIVI"]


def reference_roman(n):
    out = []
    for value, symbol in _SYMBOLS:
        count, n = divmod(n, value)
        out.append(symbol * count)
    return "".join(out)


def main():
    ws = os.path.abspath(sys.argv[1])
    numbers = list(range(1, 4000))
    numerals = [reference_roman(n) for n in numbers]
    cases = {"to": numbers, "from": numerals + INVALID}

    try:
        proc = subprocess.run(
            [sys.executable, "-I", os.path.join(HERE, "run_cases.py"), ws],
            cwd=ws,
            input=json.dumps(cases),
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        print(json.dumps({"reward": 0.0, "details": {"error": "timed out after %ds" % TIMEOUT_S}}))
        return

    results = None
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith("@@RESULT "):
            results = json.loads(line[len("@@RESULT "):])
            break
    if not results or "import_error" in results:
        error = results.get("import_error") if results else "no results"
        print(json.dumps({"reward": 0.0, "details": {"error": error, "stderr_tail": proc.stderr[-500:]}}))
        return

    got_to, got_from = results.get("to", []), results.get("from", [])
    if len(got_to) != len(numbers) or len(got_from) != len(cases["from"]):
        print(json.dumps({"reward": 0.0, "details": {"error": "wrong number of results"}}))
        return

    to_ok = sum(1 for want, got in zip(numerals, got_to) if got.get("value") == want)
    from_ok = sum(1 for want, got in zip(numbers, got_from) if got.get("value") == want)
    invalid_ok = sum(1 for got in got_from[len(numbers):] if got.get("error") == "ValueError")

    scores = {
        "to_roman": to_ok / len(numbers),
        "from_roman": from_ok / len(numbers),
        # Rejecting bad input only counts as far as valid input is accepted.
        "rejects_invalid": (invalid_ok / len(INVALID)) * (from_ok / len(numbers)),
    }
    reward = sum(scores.values()) / len(scores)
    print(json.dumps({"reward": reward, "details": {"scores": scores}}))


if __name__ == "__main__":
    main()
