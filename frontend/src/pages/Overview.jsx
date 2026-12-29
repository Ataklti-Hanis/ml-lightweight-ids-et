import { useEffect, useState } from "react";
import { api } from "../api";

const COLORS = { high: "var(--bad)", medium: "var(--warn)", low: "var(--link)" };
const level = (score) => (score >= 0.9 ? "high" : score >= 0.7 ? "medium" : "low");
const grid = { display: "grid", gap: 16, marginBottom: 16,
               gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))" };

function Bar({ label, number, max, color = "var(--link)" }) {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "110px 1fr 40px", gap: 10,
                  alignItems: "center", marginBottom: 6 }}>
      <small>{label}</small>
      <span style={{ background: "var(--tint)", borderRadius: 6 }}>
        <span style={{ display: "block", height: 10, borderRadius: 6, background: color,
                       width: (number / max) * 100 + "%" }} />
      </span>
      <small>{number}</small>
    </div>
  );
}

export default function Overview() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/overview").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!data) return <p>Loading...</p>;

  const found = (rows, name) => rows.find((r) => r.name === name)?.number || 0;
  const days = [...Array(14)].map((_, i) => {
    const name = new Date(Date.now() - (13 - i) * 86400000).toISOString().slice(0, 10);
    return { name, number: found(data.days, name) };
  });
  const most = (rows) => Math.max(1, ...rows.map((r) => r.number));

  return (
    <>
      <h1>Overview</h1>
      <p className="soft">What the model has flagged so far.</p>
      <div className="stats">
        <div className="panel"><strong>{data.new}</strong>Waiting for review</div>
        <div className="panel"><strong>{data.total}</strong>Total alerts</div>
        <div className="panel"><strong>{data.total - data.new}</strong>Reviewed</div>
      </div>

      <div className="panel" style={{ marginBottom: 16 }}>
        <h2>Alerts per day, last 14 days (UTC)</h2>
        {days.map((d) => (
          <Bar key={d.name} label={d.name} number={d.number} max={most(days)} />
        ))}
      </div>

      <div style={grid}>
        <div className="panel">
          <h2>Severity (by model score)</h2>
          {["high", "medium", "low"].map((name) => (
            <Bar key={name} label={name} number={found(data.severity, name)}
                 max={most(data.severity)} color={COLORS[name]} />
          ))}
        </div>
        <div className="panel">
          <h2>Top sources</h2>
          {data.sources.length === 0 && <p className="soft">No alerts yet.</p>}
          {data.sources.map((s) => (
            <Bar key={s.name} label={s.name} number={s.number} max={most(data.sources)} />
          ))}
        </div>
      </div>

      <div className="panel scroll">
        <h2>Latest alerts</h2>
        <table>
          <thead>
            <tr><th>Time (UTC)</th><th>Source</th><th>Destination</th>
                <th>Severity</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {data.latest.map((row) => (
              <tr key={row.id}>
                <td>{row.created_at}</td><td>{row.source}</td><td>{row.destination}</td>
                <td style={{ color: COLORS[level(row.score)], fontWeight: 600 }}>
                  {level(row.score)}
                </td>
                <td>{row.status}</td>
                <td><a href={"#alerts/" + row.id}>Review</a></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}