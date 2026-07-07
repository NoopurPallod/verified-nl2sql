"""
Ties everything together: generate -> execute -> retry-on-error -> verify.
This is the single function your API and eval harness both call.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from schema_loader import load_schema, schema_to_prompt_text
from sql_generator import generate_sql
from executor import execute_sql, ExecutionResult
from verifier import verify_result
from config import MAX_RETRIES, QUERY_TIMEOUT_SECONDS, ENABLE_VERIFICATION


@dataclass
class PipelineResult:
    question: str
    final_sql: Optional[str]
    execution: Optional[ExecutionResult]
    confidence: str
    reasoning: str
    attempts: List[dict] = field(default_factory=list)


def answer_question(question: str, db_path: str) -> PipelineResult:
    tables = load_schema(db_path)
    schema_text = schema_to_prompt_text(tables)

    sql = generate_sql(question, schema_text)
    error_feedback = None
    exec_result = None
    attempts = []

    for attempt_num in range(1, MAX_RETRIES + 1):
        exec_result = execute_sql(sql, db_path, timeout_seconds=QUERY_TIMEOUT_SECONDS)
        attempts.append({"attempt": attempt_num, "sql": sql, "success": exec_result.success,
                          "error": exec_result.error})

        if exec_result.success:
            break

        # Feed the error back and ask the model to repair its own SQL
        error_feedback = exec_result.error
        sql = generate_sql(question, schema_text, error_feedback=error_feedback)

    if ENABLE_VERIFICATION:
        verdict = verify_result(question, sql, exec_result)
    else:
        # Verification disabled -- used for the on/off comparison experiment.
        # Always reports high confidence with no actual judgment performed.
        verdict = {"confidence": "high", "reasoning": "Verification disabled for this run."}

    return PipelineResult(
        question=question,
        final_sql=sql,
        execution=exec_result,
        confidence=verdict.get("confidence", "low"),
        reasoning=verdict.get("reasoning", ""),
        attempts=attempts,
    )


if __name__ == "__main__":
    import sys
    db_path = sys.argv[1]
    question = sys.argv[2]
    result = answer_question(question, db_path)
    print(f"SQL: {result.final_sql}")
    print(f"Success: {result.execution.success if result.execution else False}")
    print(f"Rows: {result.execution.rows if result.execution else None}")
    print(f"Confidence: {result.confidence} -- {result.reasoning}")
    print(f"Attempts made: {len(result.attempts)}")