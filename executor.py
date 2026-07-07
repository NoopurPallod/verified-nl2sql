"""
Day 3: Execute SQL safely against a READ-ONLY connection, with timeout protection.
Uses a thread-based timeout (via concurrent.futures) instead of signal.alarm,
since signal.alarm/SIGALRM does not exist on Windows.
"""
import sqlite3
import concurrent.futures
from dataclasses import dataclass
from typing import Optional, List, Tuple

FORBIDDEN_KEYWORDS = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "CREATE"]


@dataclass
class ExecutionResult:
    success: bool
    rows: Optional[List[Tuple]] = None
    columns: Optional[List[str]] = None
    error: Optional[str] = None


def is_safe_query(sql: str) -> bool:
    """Reject anything that isn't a read-only SELECT. Belt-and-suspenders alongside
    the read-only connection mode below."""
    upper_sql = sql.upper()
    return not any(keyword in upper_sql for keyword in FORBIDDEN_KEYWORDS)


def _run_query(sql: str, db_path: str) -> ExecutionResult:
    """The actual query execution, run inside a worker thread so it can be timed out."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description] if cur.description else []
        return ExecutionResult(success=True, rows=rows, columns=columns)
    except sqlite3.Error as e:
        return ExecutionResult(success=False, error=str(e))
    finally:
        conn.close()


def execute_sql(sql: str, db_path: str, timeout_seconds: int = 5) -> ExecutionResult:
    if not is_safe_query(sql):
        return ExecutionResult(success=False, error="Query rejected: contains write/DDL keywords.")

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(_run_query, sql, db_path)
        try:
            return future.result(timeout=timeout_seconds)
        except concurrent.futures.TimeoutError:
            return ExecutionResult(success=False, error="Query timed out.")