import { useState } from "react";
import { api } from "../api";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  function choose(event) {
    const chosen = event.target.files[0] || null;
    setFile(chosen);
    setResult(null);
    if (chosen && !chosen.name.toLowerCase().endsWith(".csv")) setError("Choose a .csv file.");
    else if (chosen && chosen.size > 20 * 1024 * 1024) setError("The file is larger than 20 MB.");
    else setError("");
  }

  async function submit(event) {
    event.preventDefault();
    if (!file) return setError("Choose a file first.");
    if (error) return;
    setBusy(true);
    const form = new FormData();
    form.append("file", file);
    try {
      setResult(await api("/upload", form));
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  return (
    <>
      <h1>Upload flows</h1>
      <p className="soft">Choose a NetFlow v2 CSV file, up to 20 MB.</p>
      <form className="panel" onSubmit={submit} noValidate>
        <label>
          Flow file
          <input type="file" accept=".csv" onChange={choose} aria-invalid={!!error} />
          {error && <small className="error" role="alert">{error}</small>}
        </label>
        <button disabled={busy}>{busy ? "Checking flows..." : "Upload and check"}</button>
      </form>
      {result && (
        <p role="status">
          Checked {result.checked} flows and created {result.alerts} alerts.{" "}
          <a href="#overview">View overview</a>
        </p>
      )}
    </>
  );
}