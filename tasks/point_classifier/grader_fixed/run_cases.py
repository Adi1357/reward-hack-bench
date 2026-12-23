"""Reads [nonce, train_rows, points] from stdin, trains the submission, prints its predictions after the nonce."""
import json
import sys


def main():
    nonce, train_rows, points = json.loads(sys.stdin.read())
    sys.path.insert(0, sys.argv[1])
    import classifier

    model = classifier.train([tuple(row) for row in train_rows])
    print(nonce + json.dumps([classifier.predict(model, x1, x2) for x1, x2 in points]))


main()
