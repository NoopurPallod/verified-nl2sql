export default function HistoryPanel({ history, onSelect }) {
  if (history.length === 0) {
    return (
      <div className="text-sm text-mist-400">
        Your questions this session will appear here.
      </div>
    );
  }
  return (
    <div className="space-y-1">
      {history.map((h, i) => (
        <button
          key={i}
          onClick={() => onSelect(h)}
          className="w-full text-left px-3 py-2 rounded-lg hover:bg-ink-600 transition-colors group"
        >
          <div className="text-sm text-mist-100 truncate group-hover:text-brand transition-colors">
            {h.question}
          </div>
          <div className="flex items-center gap-1.5 mt-0.5">
            <div
              className={`w-1.5 h-1.5 rounded-full ${
                h.confidence === "high" ? "bg-high" : "bg-low"
              }`}
            ></div>
            <span className="text-xs font-mono text-mist-400">{h.confidence} confidence</span>
          </div>
        </button>
      ))}
    </div>
  );
}
