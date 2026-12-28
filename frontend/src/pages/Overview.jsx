import { useEffect, useState } from "react";
import { api } from "../api";

export default function Overview() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/overview").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!data) return <p>Loading...</p>;

  const stats = [
    ["Waiting for review", data.new],
    ["Total alerts", data.total],
    ["Reviewed", data.total - data.new],
  ];

  return (
    <>
      <h1>Overview</h1>
      <p className="soft">What the model has flagged so far.</p>
      <div className="stats">
        {stats.map(([label, value]) => (
          <div className="panel" key={label}><strong>{value}</strong>{label}</div>
        ))}
      </div>
      <div className="panel scroll">
        <h2>Latest alerts</h2>
        {data.latest.length === 0 ? <p>No alerts yet.</p> : (
          <table>
            <thead>
              <tr><th>Time (UTC)</th><th>Source</th><th>Destination</th><th>Status</th></tr>
            </thead>
            <tbody>
              {data.latest.map((row) => (
                <tr key={row.id}>
                  <td>{row.created_at}</td><td>{row.source}</td>
                  <td>{row.destination}</td><td>{row.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </>
  );
}