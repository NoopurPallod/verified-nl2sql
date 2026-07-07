import { useState } from "react";

export default function SchemaBrowser({ tables, loading }) {
  const [expanded, setExpanded] = useState({});

  const toggle = (name) => setExpanded((prev) => ({ ...prev, [name]: !prev[name] }));

  if (loading) {
    return <div className="text-mist-400 text-sm font-mono">Loading schema…</div>;
  }
  if (!tables || tables.length === 0) {
    return <div className="text-mist-400 text-sm">No schema loaded.</div>;
  }

  return (
    <div className="space-y-1">
      {tables.map((t) => (
        <div key={t.name}>
          <button
            onClick={() => toggle(t.name)}
            className="w-full flex items-center gap-2 py-1.5 px-2 rounded hover:bg-ink-600 transition-colors text-left group"
          >
            <span
              className={`text-mist-400 text-xs transition-transform ${
                expanded[t.name] ? "rotate-90" : ""
              }`}
            >
              ▸
            </span>
            <span className="font-mono text-sm text-mist-100 group-hover:text-brand transition-colors">
              {t.name}
            </span>
          </button>
          {expanded[t.name] && (
            <div className="pl-6 pb-2 fade-slide-in">
              {t.columns.map((c) => (
                <div key={c} className="text-xs font-mono text-mist-400 py-0.5">
                  {c}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
