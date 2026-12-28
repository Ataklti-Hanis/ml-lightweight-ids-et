import { useState } from "react";
import { api } from "../api";

const day = (offset) => new Date(Date.now() - offset * 86400000).toISOString().slice(0, 10);

export default function Reports() {
  const [start, setStart] = useState(day(30));
  const [end, setEnd] = useState(day(0));
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setData(null);
    try {
      setData(await api(`/report?start=${start}&end=${end}`));
      setError("");
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <h1>Reports</h1>
      <p className="soft">Alerts created in a period (UTC dates).</p>
      <form className="panel" onSubmit={submit} noValidate>
        <label>From<input type="date" value={start} onChange={(e) => setStart(e.target.value)} /></label>
        <label>To<input type="date" value={end} onChange={(e) => setEnd(e.target.value)} /></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button>Generate report</button>
      </form>
      {data && data.total === 0 && <p>No alerts in this period.</p>}
      {data && data.total > 0 && (
        <>
          <div className="stats">
            <div className="panel"><strong>{data.total}</strong>alerts</div>
            {data.statuses.map((s) => (
              <div className="panel" key={s.name}><strong>{s.number}</strong>{s.name}</div>
            ))}
          </div>
          {[["Top sources", data.sources], ["Top destinations", data.destinations]].map(
            ([title, rows]) => (
              <div className="panel scroll" key={title} style={{ marginBottom: 16 }}>
                <h2>{title}</h2>
                <table>
                  <thead><tr><th>Address</th><th>Alerts</th></tr></thead>
                  <tbody>
                    {rows.map((r) => <tr key={r.name}><td>{r.name}</td><td>{r.number}</td></tr>)}
                  </tbody>
                </table>
              </div>
            )
          )}
        </>
      )}
    </>
  );
}