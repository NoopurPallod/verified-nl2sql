"""
Day 6-7: Run the pipeline against a labeled test set and compute:
  - Execution accuracy (does our result match the gold query's result?)
  - Calibration precision (when we flagged low confidence, were we actually wrong?)

Saves progress incrementally to eval_progress.json after every question, and
resumes automatically from where it left off if interrupted (e.g. by a rate limit).
"""
import json
import sys
import time
from openai import RateLimitError
from executor import execute_sql
from pipeline import answer_question

PROGRESS_FILE = "eval_progress.json"


def rows_match(rows_a, rows_b) -> bool:
    """Order-insensitive comparison of result sets (standard for SQL eval)."""
    if rows_a is None or rows_b is None:
        return False
    return sorted(map(str, rows_a)) == sorted(map(str, rows_b))


def load_progress():
    try:
        with open(PROGRESS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_progress(results_log):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(results_log, f, indent=2)


def run_eval(test_set_path: str, verbose: bool = True):
    with open(test_set_path, encoding="utf-8") as f:
        test_cases = json.load(f)

    results_log = load_progress()
    already_done = {(r["question"], r["db_path"]) for r in results_log}

    if already_done:
        print(f"Resuming: {len(already_done)} questions already completed in a previous run.\n")

    for case in test_cases:
        db_path = case["db_path"]
        question = case["question"]
        gold_sql = case["gold_sql"]

        if (question, db_path) in already_done:
            continue  # skip questions we already finished before a crash/rate-limit

        try:
            gold_result = execute_sql(gold_sql, db_path)
            pipeline_result = answer_question(question, db_path)
        except RateLimitError as e:
            print(f"\nRate limit hit after {len(results_log)} questions.")
            print("Progress has been saved -- just re-run the same command later")
            print("(it will skip completed questions and continue from here).")
            print(f"\nDetails: {e}")
            save_progress(results_log)
            sys.exit(0)

        pred_rows = (
            pipeline_result.execution.rows
            if pipeline_result.execution and pipeline_result.execution.success
            else None
        )
        is_correct = rows_match(pred_rows, gold_result.rows)

        results_log.append({
            "question": question,
            "db_path": db_path,
            "predicted_sql": pipeline_result.final_sql,
            "gold_sql": gold_sql,
            "correct": is_correct,
            "confidence": pipeline_result.confidence,
            "reasoning": pipeline_result.reasoning,
            "num_attempts": len(pipeline_result.attempts),
        })

        # Save after every question -- if we crash or hit a rate limit, nothing is lost
        save_progress(results_log)

        if verbose:
            status = "PASS" if is_correct else "FAIL"
            print(f"[{status}] ({pipeline_result.confidence}) {question}")

    compute_and_print_summary(results_log)
    return results_log


def compute_and_print_summary(results_log):
    total = len(results_log)
    correct = sum(1 for r in results_log if r["correct"])
    low_confidence = [r for r in results_log if r["confidence"] == "low"]
    low_confidence_correct = sum(1 for r in low_confidence if r["correct"])

    accuracy = correct / total if total else 0
    low_conf_wrong_rate = (
        (len(low_confidence) - low_confidence_correct) / len(low_confidence)
        if low_confidence else None
    )

    summary = {
        "total_questions": total,
        "correct": correct,
        "execution_accuracy": round(accuracy, 3),
        "low_confidence_flagged": len(low_confidence),
        "low_confidence_wrong_rate": round(low_conf_wrong_rate, 3) if low_conf_wrong_rate is not None else "N/A",
    }

    print("\n=== EVAL SUMMARY ===")
    print(json.dumps(summary, indent=2))

    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "details": results_log}, f, indent=2)


if __name__ == "__main__":
    test_set_path = sys.argv[1] if len(sys.argv) > 1 else "test_set.json"
    run_eval(test_set_path)