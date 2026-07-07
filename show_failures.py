"""
Prints all genuine failures from the corrected eval results, side-by-side,
for manual review and categorization. No API calls -- reads local JSON only.

Usage: python show_failures.py eval_results_corrected.json
"""
import json
import sys


def main(results_path: str):
    with open(results_path, encoding="utf-8") as f:
        data = json.load(f)

    failures = [r for r in data["details"] if not r["correct"]]

    print(f"Total failures: {len(failures)} out of {len(data['details'])}\n")
    print("=" * 80)

    for i, r in enumerate(failures, 1):
        print(f"\n[{i}] {r['question']}")
        print(f"    DB: {r['db_path'].split('/')[-1]}")
        print(f"    Predicted: {r['predicted_sql']}")
        print(f"    Gold:      {r['gold_sql']}")
        print(f"    Verifier confidence: {r['confidence']} -- {r['reasoning']}")
        print("-" * 80)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "eval_results_corrected.json"
    main(path)