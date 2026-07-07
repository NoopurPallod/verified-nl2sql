"""
Day 8: Minimal FastAPI wrapper around the pipeline.
Run with: uvicorn api.main:app --reload --port 8000
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipeline import answer_question
from schema_loader import load_schema

app = FastAPI(title="NL2SQL with Verification")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before any real deployment
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    db_path: str
    question: str


@app.get("/")
def health_check():
    return {"message": "NL2SQL API running"}


@app.get("/schema")
def schema(db_path: str):
    tables = load_schema(db_path)
    return {
        "tables": [
            {"name": t.name, "columns": [c.name for c in t.columns]}
            for t in tables
        ]
    }


@app.post("/query")
def query(request: QueryRequest):
    result = answer_question(request.question, request.db_path)
    return {
        "question": result.question,
        "sql": result.final_sql,
        "success": result.execution.success if result.execution else False,
        "columns": result.execution.columns if result.execution and result.execution.success else None,
        "rows": result.execution.rows if result.execution and result.execution.success else None,
        "error": result.execution.error if result.execution else None,
        "confidence": result.confidence,
        "reasoning": result.reasoning,
        "num_attempts": len(result.attempts),
    }