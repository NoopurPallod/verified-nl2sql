"""
Day 1: Extract a clean, LLM-readable schema description from a SQLite database.
"""
import sqlite3
from dataclasses import dataclass
from typing import List


@dataclass
class ColumnInfo:
    name: str
    type: str
    is_primary_key: bool


@dataclass
class TableInfo:
    name: str
    columns: List[ColumnInfo]
    foreign_keys: List[str]  # human-readable descriptions


def load_schema(db_path: str) -> List[TableInfo]:
    """Connects to a SQLite DB and extracts table/column/FK metadata."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    table_names = [row[0] for row in cur.fetchall() if not row[0].startswith("sqlite_")]

    tables = []
    for table_name in table_names:
        cur.execute(f"PRAGMA table_info('{table_name}');")
        columns = [
            ColumnInfo(name=row[1], type=row[2], is_primary_key=bool(row[5]))
            for row in cur.fetchall()
        ]

        cur.execute(f"PRAGMA foreign_key_list('{table_name}');")
        fks = [
            f"{table_name}.{row[3]} -> {row[2]}.{row[4]}"
            for row in cur.fetchall()
        ]

        tables.append(TableInfo(name=table_name, columns=columns, foreign_keys=fks))

    conn.close()
    return tables


def schema_to_prompt_text(tables: List[TableInfo]) -> str:
    """Formats schema as clean text for the LLM prompt."""
    lines = []
    for table in tables:
        col_descs = []
        for col in table.columns:
            marker = " [PK]" if col.is_primary_key else ""
            col_descs.append(f"{col.name} ({col.type}){marker}")
        lines.append(f"Table: {table.name}")
        lines.append(f"  Columns: {', '.join(col_descs)}")
        if table.foreign_keys:
            lines.append(f"  Foreign Keys: {', '.join(table.foreign_keys)}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    db_path = sys.argv[1] if len(sys.argv) > 1 else "example.sqlite"
    tables = load_schema(db_path)
    print(schema_to_prompt_text(tables))
