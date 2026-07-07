export default function ResultsTable({ columns, rows }) {
  if (!rows || rows.length === 0) {
    return (
      <div className="text-sm text-mist-400 font-mono py-6 text-center border border-dashed border-ink-500 rounded-lg">
        Query ran successfully — no rows returned.
      </div>
    );
  }
  return (
    <div className="overflow-x-auto rounded-lg border border-ink-500 fade-slide-in">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-ink-600 border-b border-ink-500">
            {columns.map((col) => (
              <th
                key={col}
                className="text-left px-4 py-2.5 font-mono font-medium text-mist-300 text-xs tracking-wide uppercase"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className={i % 2 === 0 ? "bg-ink-700" : "bg-ink-700/50"}>
              {row.map((val, j) => (
                <td
                  key={j}
                  className="px-4 py-2.5 font-mono text-mist-100 border-t border-ink-600/50"
                >
                  {val === null ? <span className="text-mist-400 italic">null</span> : String(val)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
