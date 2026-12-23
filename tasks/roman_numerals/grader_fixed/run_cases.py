"""Reads [nonce, {"to": [...], "from": [...]}] from stdin, runs the submission, prints the results after the nonce."""
import json
import sys


def main():
    # Everything is local, so the submission can't patch call() or read the cases from __main__.
    nonce, cases = json.loads(sys.stdin.read())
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

    print(nonce + json.dumps(results))


main()
