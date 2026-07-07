export default function SampleQuestions({ questions, onSelect }) {
  if (!questions || questions.length === 0) return null;

  return (
    <div className="mt-3 flex flex-wrap items-center gap-2">
      <span className="text-xs font-mono text-mist-400 mr-1">Try asking:</span>
      {questions.map((q, i) => (
        <button
          key={i}
          onClick={() => onSelect(q)}
          className="text-xs font-mono text-mist-300 bg-ink-600 hover:bg-ink-500 hover:text-mist-100 border border-ink-500 rounded-full px-3 py-1.5 transition-colors"
        >
          {q}
        </button>
      ))}
    </div>
  );
}
