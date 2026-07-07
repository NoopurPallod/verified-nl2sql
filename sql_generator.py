"""
Day 2: Generate SQL from a natural language question + schema, using few-shot prompting.
Works with either Anthropic or Groq, via llm_client.py's shared call_llm() function.
"""
import re
from llm_client import call_llm

FEW_SHOT_EXAMPLES = """
Example 1:
Schema:
Table: employees
  Columns: id (INTEGER) [PK], name (TEXT), department (TEXT), salary (INTEGER)
Question: What is the average salary in the Engineering department?
SQL: SELECT AVG(salary) FROM employees WHERE department = 'Engineering';

Example 2:
Schema:
Table: orders
  Columns: id (INTEGER) [PK], customer_id (INTEGER), total_amount (REAL), order_date (TEXT)
Table: customers
  Columns: id (INTEGER) [PK], name (TEXT), state (TEXT)
Question: How many orders came from customers in Texas?
SQL: SELECT COUNT(*) FROM orders JOIN customers ON orders.customer_id = customers.id WHERE customers.state = 'Texas';
"""

SYSTEM_PROMPT = """You are a SQL generation engine. Given a database schema and a natural
language question, output ONLY a single valid SQLite SQL query. No explanation, no markdown
fences, no commentary — just the raw SQL statement ending in a semicolon."""


def generate_sql(question: str, schema_text: str, error_feedback: str = None) -> str:
    """
    Generates SQL for a question given a schema.
    If error_feedback is provided, this is a repair attempt (Day 4).
    """
    user_prompt = f"{FEW_SHOT_EXAMPLES}\n\nSchema:\n{schema_text}\n\nQuestion: {question}\n"

    if error_feedback:
        user_prompt += (
            f"\nA previous attempt failed with this error:\n{error_feedback}\n"
            f"Fix the SQL and try again. Output ONLY the corrected SQL."
        )
    else:
        user_prompt += "\nSQL:"

    raw_text = call_llm(SYSTEM_PROMPT, user_prompt, max_tokens=500)
    return _clean_sql(raw_text)


def _clean_sql(raw_text: str) -> str:
    """Strips markdown fences and stray commentary the model might add anyway."""
    text = re.sub(r"```sql|```", "", raw_text).strip()
    match = re.search(r"(SELECT|INSERT|UPDATE|DELETE|WITH)\s.+;", text, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(0).strip()
    return text
