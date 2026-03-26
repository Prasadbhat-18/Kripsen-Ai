import type { DetectedItem } from "@/lib/types";

type LogViewerProps = {
  content: string;
  items: DetectedItem[];
};

const SENSITIVE_SEVERITIES = new Set(["High", "Critical"]);

export function LogViewer({ content, items }: LogViewerProps) {
  const lines = content.split(/\r?\n/);
  const lineSeverityMap = new Map<number, string>();

  for (const item of items) {
    if (!item.line) {
      continue;
    }
    const existing = lineSeverityMap.get(item.line);
    if (!existing || (SENSITIVE_SEVERITIES.has(item.severity) && !SENSITIVE_SEVERITIES.has(existing))) {
      lineSeverityMap.set(item.line, item.severity);
    }
  }

  return (
    <section className="panel log-viewer">
      <h3>Log Visualization</h3>
      <div className="log-rows" role="log" aria-live="polite">
        {lines.map((line, index) => {
          const lineNumber = index + 1;
          const severity = lineSeverityMap.get(lineNumber);
          return (
            <div key={`${lineNumber}-${line.slice(0, 12)}`} className={`log-line ${severity ? severity.toLowerCase() : ""}`}>
              <span className="line-number">{lineNumber.toString().padStart(3, "0")}</span>
              <code>{line || " "}</code>
            </div>
          );
        })}
      </div>
    </section>
  );
}
