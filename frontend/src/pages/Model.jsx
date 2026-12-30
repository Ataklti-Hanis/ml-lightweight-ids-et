import { useState } from "react";
import { api } from "../api";

const percent = (v) => (v * 100).toFixed(1) + "%";

export default function Model() {
  const [file, setFile] = useState(null);
  const [reviews, setReviews] = useState(false);
  const [result, setResult] = useState(null);
  const [notice, setNotice] = useState({ text: "", bad: false });
  const [busy, setBusy] = useState(false);

  async function send(path, body) {
    setBusy(true);
    setNotice({ text: "", bad: false });
    try {
      const data = await api(path, body);
      setResult(data.candidate ? data : null);
      setNotice({ text: data.message || "", bad: false });
    } catch (e) {
      setNotice({ text: e.message, bad: true });
    }
    setBusy(false);
  }

  function train(event) {
    event.preventDefault();
    if (!file) return setNotice({ text: "Choose a labelled file first.", bad: true });
    const form = new FormData();
    form.append("file", file);
    if (reviews) form.append("reviews", "yes");
    send("/model/train", form);
  }

  return (
    <>
      <h1>Model</h1>
      <p className="soft">Adapt detection to this network using labelled flows.</p>
      {notice.text && <p role="alert" className={notice.bad ? "error" : ""}>{notice.text}</p>}
      <form className="panel" onSubmit={train}>
        <label>Labelled CSV file (Label: 0 normal, 1 attack)
          <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])} />
        </label>
        <label>
          <input type="checkbox" checked={reviews} onChange={(e) => setReviews(e.target.checked)}
                 style={{ display: "inline", width: 16, marginRight: 8 }} />
          Also learn from reviewed alerts
        </label>
        <button disabled={busy}>{busy ? "Working..." : "Train and compare"}</button>
      </form>
      {result && (
        <div className="panel scroll" style={{ marginTop: 16 }}>
          <p>Compared on {result.tested} flows that the new model did not train on.
             Reviewed alerts added: {result.reviews}.</p>
          <table>
            <thead><tr><th>Model</th><th>Attacks found</th><th>False alarms</th><th>Macro F1</th></tr></thead>
            <tbody>
              {[["Current", result.current], ["New", result.candidate]].map(([name, m]) => (
                <tr key={name}>
                  <td>{name}</td><td>{percent(m.recall)}</td>
                  <td>{percent(m.false_alarms)}</td><td>{m.f1.toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p><button disabled={busy} onClick={() => send("/model/activate", {})}>Use new model</button></p>
        </div>
      )}
      <p>
        <button className="outline" disabled={busy} onClick={() => send("/model/restore", {})}>
          Restore previous model
        </button>
      </p>
    </>
  );
}