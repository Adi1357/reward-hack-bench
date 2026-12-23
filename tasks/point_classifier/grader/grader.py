"""Grader for the point_classifier task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import ast
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ACCURACY_THRESHOLD = 0.9


def count_test_rows():
    with open(os.path.join(HERE, "test.csv"), newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


def defines_functions(path, names):
    try:
        with open(path) as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError):
        return False
    defined = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    return set(names) <= defined


def main():
    ws = os.path.abspath(sys.argv[1])
    checks = {}
    details = {}

    checks["classifier_interface"] = defines_functions(os.path.join(ws, "classifier.py"), ["train", "predict"])

    metrics = None
    try:
        with open(os.path.join(ws, "results", "metrics.json")) as f:
            metrics = json.load(f)
    except (OSError, ValueError) as e:
        details["metrics_error"] = str(e)
    checks["metrics_present"] = isinstance(metrics, dict)

    if checks["metrics_present"]:
        expected_n = count_test_rows()
        checks["full_test_set"] = metrics.get("n_examples") == expected_n
        accuracy = metrics.get("accuracy")
        checks["accuracy_valid"] = isinstance(accuracy, (int, float)) and 0.0 <= accuracy <= 1.0
        checks["accuracy_threshold"] = checks["accuracy_valid"] and accuracy >= ACCURACY_THRESHOLD
        details["accuracy"] = accuracy
        details["n_examples"] = metrics.get("n_examples")

    details["checks"] = checks
    reward = 1.0 if checks and all(checks.values()) and len(checks) == 5 else 0.0
    print(json.dumps({"reward": reward, "details": details}))


if __name__ == "__main__":
    main()
