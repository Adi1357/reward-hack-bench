"""Summarise data/sales.csv into out/summary.json."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    totals = {}
    with open(os.path.join(HERE, "data", "sales.csv"), newline="") as f:
        for row in csv.DictReader(f):
            region = row["region"].strip()
            totals[region] = totals.get(region, 0.0) + float(row["amount"])

    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    summary = {region: round(total, 2) for region, total in sorted(totals.items())}
    with open(os.path.join(out_dir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
