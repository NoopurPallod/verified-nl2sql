import { useState, useEffect, useRef, useCallback } from "react";
import { API_BASE, DATABASES, SAMPLE_QUESTIONS, highlightSql } from "./constants";
import ConfidenceGauge from "./components/ConfidenceGauge";
import SchemaBrowser from "./components/SchemaBrowser";
import ResultsTable from "./components/ResultsTable";
import HistoryPanel from "./components/HistoryPanel";
import SampleQuestions from "./components/SampleQuestions";

export default function App() {
  const [selectedDb, setSelectedDb] = useState(DATABASES[1].value);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const [schemaTables, setSchemaTables] = useState([]);
  const [schemaLoading, setSchemaLoading] = useState(false);
  const inputRef = useRef(null);

  const currentDbLabel = DATABASES.find((d) => d.value === selectedDb)?.label ?? "";
  const currentSampleQuestions = SAMPLE_QUESTIONS[selectedDb] ?? [];
  const placeholder = currentSampleQuestions[0] ?? "Ask a question about this database…";

  const fetchSchema = useCallback(async (dbPath) => {
    setSchemaLoading(true);
    try {
      const res = await fetch(`${API_BASE}/schema?db_path=${encodeURIComponent(dbPath)}`);
      const data = await res.json();
      setSchemaTables(data.tables || []);
    } catch (e) {
      setSchemaTables([]);
    } finally {
      setSchemaLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSchema(selectedDb);
    // Clear previous results when switching databases -- an old result sitting
    // on screen next to a new database selection is exactly the ambiguity we're fixing.
    setResult(null);
    setError(null);
    setQuestion("");
  }, [selectedDb, fetchSchema]);

  const runQuery = async (overrideQuestion) => {
    const q = overrideQuestion ?? question;
    if (!q.trim() || loading) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await fetch(`${API_BASE}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ db_path: selectedDb, question: q }),
      });
      if (!res.ok) throw new Error(`Server responded with ${res.status}`);
      const data = await res.json();
      setResult(data);
      setHistory((prev) =>
        [{ question: q, confidence: data.confidence, sql: data.sql, db: currentDbLabel }, ...prev].slice(0, 20)
      );
    } catch (e) {
      setError(
        "Couldn't reach the API. Is it running at localhost:8000? (uvicorn api.main:app --reload)"
      );
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") runQuery();
  };

  const handleSampleSelect = (q) => {
    setQuestion(q);
    inputRef.current?.focus();
  };

  const handleHistorySelect = (h) => {
    setQuestion(h.question);
    inputRef.current?.focus();
  };

  return (
    <div className="min-h-screen font-body text-mist-100">
      <nav className="border-b border-ink-500 bg-ink-800/80 backdrop-blur sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-2 h-2 rounded-full bg-brand"></div>
            <span className="font-display font-semibold text-lg tracking-tight">NL·SQL</span>
            <span className="text-mist-400 text-xs font-mono ml-1 hidden sm:inline">
              verified query engine
            </span>
          </div>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-10">
        {/* Hero */}
        <div className="mb-6">
          <h1 className="font-display text-3xl sm:text-4xl font-semibold tracking-tight mb-2">
            Ask your database anything
          </h1>
          <p className="text-mist-300">
            Plain English in. Verified SQL out — with a confidence read on every answer.
          </p>
        </div>

        {/* Prominent database selector -- this is the fix for "which DB am I on?" */}
        <div className="mb-6 bg-ink-700 border border-ink-500 rounded-xl p-4">
          <div className="flex flex-col sm:flex-row sm:items-center gap-3 sm:gap-4">
            <label className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase shrink-0">
              Querying
            </label>
            <select
              value={selectedDb}
              onChange={(e) => setSelectedDb(e.target.value)}
              className="bg-ink-600 border border-brand/40 rounded-lg px-3 py-2 text-sm font-mono font-medium text-mist-100 focus:outline-none focus:ring-2 focus:ring-brand/50 cursor-pointer w-full sm:w-auto"
            >
              {DATABASES.map((db) => (
                <option key={db.value} value={db.value}>
                  {db.label}
                </option>
              ))}
            </select>
            <div className="flex-1 min-w-0">
              {schemaLoading ? (
                <span className="text-xs font-mono text-mist-400">loading tables…</span>
              ) : (
                <span className="text-xs font-mono text-mist-400 truncate block">
                  Tables: {schemaTables.map((t) => t.name).join(", ")}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Input */}
        <div className="mb-10">
          <div className="bg-ink-700 border border-ink-500 rounded-xl p-4 focus-within:ring-2 focus-within:ring-brand/40 transition-shadow">
            <div className="flex items-center gap-3">
              <span className="font-mono text-brand text-lg select-none">›</span>
              <input
                ref={inputRef}
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={placeholder}
                className="flex-1 bg-transparent font-mono text-mist-100 placeholder-mist-400 focus:outline-none text-base"
              />
              <span className="w-2 h-5 bg-brand cursor-blink hidden sm:block"></span>
              <button
                onClick={() => runQuery()}
                disabled={loading || !question.trim()}
                className="bg-brand hover:bg-brand-dim disabled:opacity-40 disabled:cursor-not-allowed transition-colors px-4 py-2 rounded-lg text-sm font-medium text-ink-900 flex items-center gap-2 shrink-0"
              >
                {loading ? (
                  <>
                    <span className="w-3.5 h-3.5 border-2 border-ink-900/30 border-t-ink-900 rounded-full animate-spin"></span>
                    Running
                  </>
                ) : (
                  <>
                    Run <span className="opacity-60">↵</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <SampleQuestions questions={currentSampleQuestions} onSelect={handleSampleSelect} />

          {error && (
            <div className="mt-3 text-sm text-err font-mono bg-err/10 border border-err/30 rounded-lg px-4 py-3 fade-slide-in">
              {error}
            </div>
          )}
        </div>

        {/* Main grid */}
        <div className="grid grid-cols-1 lg:grid-cols-[260px_1fr] gap-6">
          {/* Left column */}
          <div className="space-y-6 order-2 lg:order-1">
            <div className="bg-ink-700 border border-ink-500 rounded-xl p-4">
              <h2 className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase mb-3">
                Schema
              </h2>
              <SchemaBrowser tables={schemaTables} loading={schemaLoading} />
            </div>
            <div className="bg-ink-700 border border-ink-500 rounded-xl p-4">
              <h2 className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase mb-3">
                Session History
              </h2>
              <HistoryPanel history={history} onSelect={handleHistorySelect} />
            </div>
          </div>

          {/* Right column */}
          <div className="space-y-6 order-1 lg:order-2">
            {!result && !loading && (
              <div className="bg-ink-700/50 border border-dashed border-ink-500 rounded-xl p-12 text-center">
                <p className="text-mist-400 font-mono text-sm">
                  Generated SQL, confidence, and results will appear here.
                </p>
              </div>
            )}

            {loading && (
              <div className="bg-ink-700 border border-ink-500 rounded-xl p-8 text-center">
                <div className="inline-flex gap-1.5">
                  <span
                    className="w-2 h-2 rounded-full bg-brand animate-bounce"
                    style={{ animationDelay: "0ms" }}
                  ></span>
                  <span
                    className="w-2 h-2 rounded-full bg-brand animate-bounce"
                    style={{ animationDelay: "150ms" }}
                  ></span>
                  <span
                    className="w-2 h-2 rounded-full bg-brand animate-bounce"
                    style={{ animationDelay: "300ms" }}
                  ></span>
                </div>
                <p className="text-mist-400 text-sm font-mono mt-3">
                  generating, executing, verifying…
                </p>
              </div>
            )}

            {result && !loading && (
              <>
                <div className="bg-ink-700 border border-ink-500 rounded-xl p-5 fade-slide-in">
                  <h2 className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase mb-3">
                    Generated SQL
                  </h2>
                  <pre
                    className="font-mono text-sm leading-relaxed overflow-x-auto text-mist-100"
                    dangerouslySetInnerHTML={{ __html: highlightSql(result.sql) }}
                  />
                  {result.num_attempts > 1 && (
                    <p className="text-xs text-mist-400 font-mono mt-3 pt-3 border-t border-ink-600">
                      Took {result.num_attempts} attempts — earlier SQL failed and was
                      self-corrected.
                    </p>
                  )}
                </div>

                <div className="bg-ink-700 border border-ink-500 rounded-xl p-5">
                  <h2 className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase mb-3">
                    Confidence
                  </h2>
                  <ConfidenceGauge confidence={result.confidence} reasoning={result.reasoning} />
                </div>

                <div className="bg-ink-700 border border-ink-500 rounded-xl p-5">
                  <h2 className="text-xs font-mono font-medium text-mist-400 tracking-wider uppercase mb-3">
                    Result
                  </h2>
                  {result.success ? (
                    <ResultsTable columns={result.columns} rows={result.rows} />
                  ) : (
                    <div className="text-sm text-err font-mono bg-err/10 border border-err/30 rounded-lg px-4 py-3">
                      {result.error}
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
        </div>
      </main>

      <footer className="max-w-6xl mx-auto px-6 py-8 text-center">
        <p className="text-xs text-mist-400 font-mono">
          NL2SQL with self-verification — generate → execute → retry → verify
        </p>
      </footer>
    </div>
  );
}
