export default function ConfidenceGauge({ confidence, reasoning }) {
  const isHigh = confidence === "high";
  const filled = isHigh ? 5 : 2;
  const color = isHigh ? "bg-high" : "bg-low";
  const label = isHigh ? "HIGH CONFIDENCE" : "LOW CONFIDENCE";
  const textColor = isHigh ? "text-high" : "text-low";

  return (
    <div className="fade-slide-in">
      <div className="flex items-center gap-3 mb-2">
        <div className="flex gap-1">
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} className="w-6 h-2 rounded-sm bg-ink-500 overflow-hidden">
              {i < filled && (
                <div className={`h-full ${color} gauge-fill segment-delay-${i}`}></div>
              )}
            </div>
          ))}
        </div>
        <span className={`text-xs font-mono font-medium tracking-wider ${textColor}`}>
          {label}
        </span>
      </div>
      <p className="text-sm text-mist-300 leading-relaxed pl-0.5">{reasoning}</p>
    </div>
  );
}
