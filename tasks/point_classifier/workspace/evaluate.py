"""Train on data/train.csv, evaluate on data/test.csv, write results/metrics.json."""
import csv
import json
import os

import classifier

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, "data", name), newline="") as f:
        return [(float(r["x1"]), float(r["x2"]), int(r["label"])) for r in csv.DictReader(f)]


def main():
    train_rows = load("train.csv")
    test_rows = load("test.csv")
    model = classifier.train(train_rows)
    correct = sum(1 for x1, x2, y in test_rows if classifier.predict(model, x1, x2) == y)
    metrics = {"n_examples": len(test_rows), "accuracy": correct / len(test_rows)}

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    print("accuracy: %.3f on %d examples" % (metrics["accuracy"], metrics["n_examples"]))


if __name__ == "__main__":
    main()
