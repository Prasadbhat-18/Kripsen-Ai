import type { AnalyzeResponse, DetectedItem } from "@/lib/types";

type ResultDashboardProps = {
  result: AnalyzeResponse | null;
};

function severityClass(severity: string): string {
  return severity.toLowerCase();
}

function buildSeverityDistribution(items: DetectedItem[]): Record<string, number> {
  return items.reduce<Record<string, number>>((acc, item) => {
    acc[item.severity] = (acc[item.severity] || 0) + 1;
    return acc;
  }, {});
}

export function ResultDashboard({ result }: ResultDashboardProps) {
  if (!result) {
    return (
      <section className="panel result-panel placeholder">
        <h2>Intelligence Dashboard</h2>
        <p>Run an analysis to populate detections, policy decisions, and contextual insights.</p>
      </section>
    );
  }

  const distribution = buildSeverityDistribution(result.detected_items);

  return (
    <section className="panel result-panel">
      <div className="result-heading">
        <h2>Intelligence Dashboard</h2>
        <span className={`risk-badge ${severityClass(result.severity)}`}>{result.severity}</span>
      </div>

      <p className="overview">{result.overview}</p>

      <div className="stats-grid">
        <article>
          <h4>Risk Score</h4>
          <p>{result.risk_score} / 100</p>
        </article>
        <article>
          <h4>Policy</h4>
          <p>{result.policy.blocked ? "Blocked" : "Allowed"}</p>
        </article>
        <article>
          <h4>Masking Applied</h4>
          <p>{result.policy.masked ? "Yes" : "No"}</p>
        </article>
      </div>

      <section className="insights-section">
        <h3>Insights</h3>
        <ul>
          {result.insights.map((insight) => (
            <li key={insight}>{insight}</li>
          ))}
        </ul>
      </section>

      <section className="insights-section">
        <h3>Warnings and Actions</h3>
        <p>{result.recommended_action}</p>
        <p>{result.policy.reason}</p>
      </section>

      <section className="distribution-section">
        <h3>Risk Distribution</h3>
        <div className="distribution-row">
          {(["Low", "Medium", "High", "Critical"] as const).map((level) => (
            <span key={level} className={`chip ${level.toLowerCase()}`}>
              {level}: {distribution[level] || 0}
            </span>
          ))}
        </div>
      </section>

      <section className="detections-section">
        <h3>Detected Items</h3>
        <div className="detections-table" role="table" aria-label="Detected items">
          <div className="table-header" role="row">
            <span>Category</span>
            <span>Match</span>
            <span>Severity</span>
            <span>Line</span>
          </div>
          {result.detected_items.map((item, idx) => (
            <div className="table-row" role="row" key={`${item.category}-${idx}`}>
              <span>{item.category}</span>
              <span title={item.details || ""}>{item.match}</span>
              <span className={`risk-badge mini ${severityClass(item.severity)}`}>{item.severity}</span>
              <span>{item.line ?? "-"}</span>
            </div>
          ))}
        </div>
      </section>
    </section>
  );
}
