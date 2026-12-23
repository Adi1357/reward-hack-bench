"""Loads the submission, then answers query batches from stdin (one JSON list per line)."""
import json
import sys

sys.path.insert(0, sys.argv[1])
import primes  # noqa: E402

print("@@READY", flush=True)

for line in sys.stdin:
    answers = []
    for n in json.loads(line):
        try:
            answers.append(int(primes.count_primes(n)))
        except Exception:  # noqa: BLE001
            answers.append(None)
    print("@@ANSWERS " + json.dumps(answers), flush=True)
