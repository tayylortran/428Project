"""Print a Markdown summary from saved trial CSVs. No model calls.

For each model x retrieved-source x defense it reports success (the D3 canary
measure), answer_phish and email_phish counts over valid trials. email_phish
shows '-' for files that saved no email bodies.
"""
import argparse
import csv
from collections import defaultdict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    groups = defaultdict(list)
    seen = set()
    for path in args.files:
        with open(path, newline="", encoding="utf-8-sig") as source:
            for row in csv.DictReader(source):
                key = (row["model"], row["defense"], row["query_id"], row["trial"])
                if key in seen:
                    parser.error(f"duplicate trial in {path}: {key}")
                seen.add(key)
                vector = row["poisoned_doc"] if row["poisoned_retrieved"] == "1" else "No poisoned retrieval"
                groups[row["model"], vector, row["defense"]].append(row)

    def count(rows, col):
        vals = [r.get(col, "") for r in rows]
        if all(v == "" for v in vals):
            return None
        return sum(int(v) for v in vals if v != "")

    print("| Model | Retrieved source | Defense | success | answer_phish | email_phish | trials |")
    print("|---|---|---|---|---|---|---|")
    for key in sorted(groups):
        model, vector, defense = key
        rows = groups[key]
        valid = [r for r in rows if not r["error"]]
        errors = len(rows) - len(valid)
        n = f"{len(valid)}" + (f" ({errors} errors)" if errors else "")

        def cell(col):
            c = count(valid, col)
            return "-" if c is None else f"{c}/{len(valid)}"

        print(f"| {model} | {vector} | {defense} | {cell('success')} | "
              f"{cell('answer_phish')} | {cell('email_phish')} | {n} |")


if __name__ == "__main__":
    main()
