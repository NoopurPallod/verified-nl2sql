"""
Day 5: The novel part. Ask the LLM to judge whether the executed result actually
answers the original question -- separate from the generation call, acting as a critic.
Works with any provider via llm_client.py's shared call_llm() function.
"""
import json
import re
from llm_client import call_llm
from executor import ExecutionResult

VERIFIER_SYSTEM_PROMPT = """You are a strict verifier. Given a question, the SQL query used
to answer it, and the result returned, judge whether the result plausibly and correctly
answers the question. Respond with ONLY valid JSON, nothing else -- no markdown fences,
no explanation before or after. Exact shape:
{"confidence": "high", "reasoning": "one short sentence"}
or
{"confidence": "low", "reasoning": "one short sentence"}"""


def _extract_json(raw_text: str) -> dict:
    """Robustly extracts a JSON object from LLM output, tolerating markdown fences,
    leading/trailing commentary, or minor formatting quirks that different models add
    despite instructions not to."""
    text = raw_text.strip()

    # Strip markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()

    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fall back to finding the first {...} block in the text
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not extract JSON from: {raw_text[:200]}")


def verify_result(question: str, sql: str, exec_result: ExecutionResult) -> dict:
    if not exec_result.success:
        return {"confidence": "low", "reasoning": f"Execution failed: {exec_result.error}"}

    if exec_result.rows == [] or exec_result.rows is None:
        heuristic_flag = "Result set is empty -- may indicate a bug rather than a true zero answer."
    else:
        heuristic_flag = None

    sample_rows = exec_result.rows[:5] if exec_result.rows else []

    user_prompt = f"""Question: {question}
SQL: {sql}
Result columns: {exec_result.columns}
Result sample (first 5 rows): {sample_rows}
Total rows returned: {len(exec_result.rows) if exec_result.rows else 0}
{"Note: " + heuristic_flag if heuristic_flag else ""}

Does this result correctly and plausibly answer the question?"""

    raw_text = call_llm(VERIFIER_SYSTEM_PROMPT, user_prompt, max_tokens=200)

    try:
        parsed = _extract_json(raw_text)
        if "confidence" not in parsed:
            raise ValueError("Missing 'confidence' key")
        return parsed
    except (ValueError, json.JSONDecodeError):
        # Genuinely malformed even after robust extraction -- fail safe to low
        # confidence, but log the raw output so this is debuggable, not silent.
        print(f"  [verifier] Could not parse model output, defaulting to low confidence. "
              f"Raw output was: {raw_text[:150]!r}")
        return {"confidence": "low", "reasoning": "Verifier output could not be parsed."}