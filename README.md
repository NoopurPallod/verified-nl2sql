# NL2SQL with Self-Verification

A natural-language-to-SQL system that doesn't just generate queries — it executes them,
checks its own work, retries on failure, and reports a confidence level instead of
blindly returning an answer.

## How it works

1. **Generate** — LLM reads the question + DB schema, writes SQL (`sql_generator.py`)
2. **Execute** — SQL runs against a sandboxed, read-only SQLite connection with a timeout (`executor.py`)
3. **Retry-on-error** — if execution fails, the error is fed back to the LLM to self-correct, up to `MAX_RETRIES` times (`pipeline.py`)
4. **Verify** — a second, separate LLM call judges whether the result actually answers the question, returning a confidence flag (`verifier.py`)
5. **Evaluate** — run against a labeled test set to get real accuracy numbers, not vibes (`eval_harness.py`)

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root. You can use **either** Anthropic **or** Groq
(Groq is free, no credit card needed — get a key at https://console.groq.com/keys):

**Using Groq (free):**
```
PROVIDER=groq
GROQ_API_KEY=your_groq_key_here
```

**Using Anthropic (paid):**
```
PROVIDER=anthropic
ANTHROPIC_API_KEY=your_anthropic_key_here
```

The code auto-detects which provider to use from `PROVIDER` in `.env` — no code changes needed
to switch. `llm_client.py` is the shared wrapper both `sql_generator.py` and `verifier.py` call.

## Quickstart (sample DB included)

A tiny sample database (`data/company.sqlite`) and test set (`test_set.json`) are
included so you can run everything immediately, before plugging in Spider or your own data.

```bash
# Ask a single question
python pipeline.py data/company.sqlite "What is the average salary in Engineering?"

# Run the full eval harness
python eval_harness.py test_set.json

# Run the API
uvicorn api.main:app --reload --port 8000
# then POST to http://localhost:8000/query with {"db_path": "data/company.sqlite", "question": "..."}
```

## Next steps to build this out (see the day-by-day plan below)

### Day 1 — Setup & Data ✅ (done — sample DB + schema_loader.py provided)
- [ ] Swap in the real **Spider dataset**: https://yale-lily.github.io/spider
      (pick 5-10 of its SQLite DBs to keep scope sane)

### Day 2 — Generation ✅ (done — sql_generator.py)
- [ ] Tune the few-shot examples in `FEW_SHOT_EXAMPLES` using a couple of examples
      from whichever DBs you pick, for better accuracy on your specific domain

### Day 3 — Execution ✅ (done — executor.py, read-only + timeout enforced)

### Day 4 — Retry loop ✅ (done — built into pipeline.py)

### Day 5 — Verification ✅ (done — verifier.py)
- [ ] Consider adding more heuristic checks (e.g., type-shape checks: "how many" questions
      should return a single number)

### Day 6-7 — Eval Harness ✅ (scaffold done — eval_harness.py)
- [ ] Build out `test_set.json` with 100-150 real Spider question/gold-SQL pairs
- [ ] Run with verification ON vs OFF (comment out the verify_result call) and compare
      execution_accuracy between the two — **this delta is your headline resume number**
- [ ] Check `low_confidence_wrong_rate` in the output — this tells you if your confidence
      signal is actually meaningful (high wrong-rate among "low confidence" flags = good calibration)

### Day 8 — API ✅ (done — api/main.py)
- [ ] Build a simple frontend (React or plain HTML) that hits this API and shows:
      question box → generated SQL → result table → confidence badge

### Day 9 — Polish
- [ ] Write up 3-5 failure cases in this README with honest analysis of *why* they failed
      (ambiguous question? complex join? schema misunderstanding?) — this is what
      separates a real engineering project from a demo
- [ ] Deploy backend (Render) + frontend (Vercel) if time allows

## Resume bullet template (fill in your actual numbers from eval_results.json)

> "Built a natural-language-to-SQL system with a self-verification and retry loop;
> benchmarked on Spider dataset, improving execution accuracy from X% to Y% and
> achieving Z% precision on low-confidence flagging."

## Notes on the code

- `executor.py` enforces read-only DB access at the SQLite driver level (`mode=ro`) as well
  as a keyword blocklist — defense in depth, not just prompt-trust
- The timeout mechanism (`signal.alarm`) works on Unix/Mac; on Windows you'll need to swap
  it for a thread-based timeout (e.g., `concurrent.futures` with a timeout)
- `MODEL_NAME` in `config.py` defaults to Claude Sonnet — swap for any model you have API access to
