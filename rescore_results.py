"""
Re-scores eval_results.json with a column-order-insensitive comparison, without
making any new API calls. Fixes a bug in the original eval_harness.py's rows_match,
which did exact tuple comparison and penalized answers that retrieved the correct
data in a different column order (e.g. (count, city) vs (city, count)).

Usage: python rescore_results.py
"""
import json
from executor import execute_sql


def normalize_row(row):
    """Sort values within a row so column order doesn't matter."""
    return tuple(sorted(str(v) for v in row))


def rows_match_order_insensitive(rows_a, rows_b):
    if rows_a is None or rows_b is None:
        return False
    norm_a = sorted(normalize_row(r) for r in rows_a)
    norm_b = sorted(normalize_row(r) for r in rows_b)
    return norm_a == norm_b


def main():
    with open("eval_results.json", encoding="utf-8") as f:
        data = json.load(f)

    details = data["details"]
    old_correct = sum(1 for r in details if r["correct"])
    new_correct = 0
    flipped_to_correct = []

    for r in details:
        gold_result = execute_sql(r["gold_sql"], r["db_path"])
        pred_result = execute_sql(r["predicted_sql"], r["db_path"])

        pred_rows = pred_result.rows if pred_result.success else None
        new_is_correct = rows_match_order_insensitive(pred_rows, gold_result.rows)

        if new_is_correct and not r["correct"]:
            flipped_to_correct.append(r["question"])

        r["correct_original_scoring"] = r["correct"]
        r["correct"] = new_is_correct
        if new_is_correct:
            new_correct += 1

    total = len(details)
    print(f"Original scoring: {old_correct}/{total} = {old_correct/total:.3f}")
    print(f"Corrected scoring: {new_correct}/{total} = {new_correct/total:.3f}")
    print(f"\n{len(flipped_to_correct)} questions flipped from FAIL to PASS due to column-order fix:")
    for q in flipped_to_correct:
        print(f"  - {q}")

    # Recompute calibration with corrected scoring
    low_conf = [r for r in details if r["confidence"] == "low"]
    low_conf_correct = sum(1 for r in low_conf if r["correct"])
    low_conf_wrong_rate = (len(low_conf) - low_conf_correct) / len(low_conf) if low_conf else None

    summary = {
        "total_questions": total,
        "correct": new_correct,
        "execution_accuracy": round(new_correct / total, 3),
        "low_confidence_flagged": len(low_conf),
        "low_confidence_wrong_rate": round(low_conf_wrong_rate, 3) if low_conf_wrong_rate else "N/A",
    }
    print("\n=== CORRECTED SUMMARY ===")
    print(json.dumps(summary, indent=2))

    with open("eval_results_corrected.json", "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "details": details}, f, indent=2)
    print("\nSaved full corrected results to eval_results_corrected.json")


if __name__ == "__main__":
    main()