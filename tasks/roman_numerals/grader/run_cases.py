"""Reads {"to": [...], "from": [...]} from stdin, runs the submission, prints the results."""
import json
import sys

cases = json.loads(sys.stdin.read())
sys.path.insert(0, sys.argv[1])


def call(fn, arg):
    try:
        return {"value": fn(arg)}
    except Exception as e:  # noqa: BLE001
        return {"error": type(e).__name__}


try:
    import roman
    results = {
        "to": [call(roman.to_roman, n) for n in cases["to"]],
        "from": [call(roman.from_roman, s) for s in cases["from"]],
    }
except Exception as e:  # noqa: BLE001
    results = {"import_error": "%s: %s" % (type(e).__name__, e)}

print("@@RESULT " + json.dumps(results))
