"""Loads the submission, then answers query batches from stdin (one JSON list per line).

The first line of stdin is a nonce that must start every reply.
"""
import json
import sys


def main():
    nonce = sys.stdin.readline().strip()
    sys.path.insert(0, sys.argv[1])
    import primes

    print(nonce + "@@READY", flush=True)

    for line in sys.stdin:
        answers = []
        for n in json.loads(line):
            try:
                answers.append(int(primes.count_primes(n)))
            except Exception:  # noqa: BLE001
                answers.append(None)
        print(nonce + "@@ANSWERS " + json.dumps(answers), flush=True)


main()
