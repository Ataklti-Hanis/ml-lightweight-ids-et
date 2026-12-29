import { useEffect, useState } from "react";
import { api } from "../api";

function Status({ value }) {
  return <span className={"badge " + value}>{value}</span>;
}

function List() {
  const [data, setData] = useState(null);
  const [number, setNumber] = useState(1);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const [picked, setPicked] = useState([]);
  const [version, setVersion] = useState(0);
  const [error, setError] = useState("");
  const query = new URLSearchParams({ status, q: search }).toString();

  useEffect(() => {
    let current = true;
    api(`/alerts?p=${number}&${query}`)
      .then((d) => current && (setData(d), setPicked([]), setError("")))
      .catch((e) => current && setError(e.message));
    return () => { current = false; };
  }, [number, query, version]);

  const toggle = (id) =>
    setPicked((old) => (old.includes(id) ? old.filter((x) => x !== id) : [...old, id]));

  async function mark(value) {
    try {
      await api("/alerts/bulk", { ids: picked, status: value });
      setVersion((v) => v + 1);
    } catch (e) {
      setError(e.message);
    }
  }

  const rows = data?.rows || [];

  return (
    <>
      <h1>Alerts</h1>
      <p className="soft">{data ? data.total + " alerts match, newest first." : "Loading..."}</p>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="actions" style={{ marginBottom: 14 }}>
        <input placeholder="Search address" aria-label="Search address" value={search}
               style={{ width: 240, marginTop: 0 }}
               onChange={(e) => { setSearch(e.target.value); setNumber(1); }} />
        <select aria-label="Status" value={status} style={{ width: 180, marginTop: 0 }}
                onChange={(e) => { setStatus(e.target.value); setNumber(1); }}>
          <option value="">All statuses</option>
          <option>new</option>
          <option>confirmed</option>
          <option>false alarm</option>
        </select>
        <a href={"/api/alerts/export?" + query}>Export CSV</a>
      </div>
      <div className="actions" style={{ marginBottom: 14 }}>
        <span>{picked.length} selected</span>
        <button disabled={!picked.length} onClick={() => mark("confirmed")}>Mark confirmed</button>
        <button className="outline" disabled={!picked.length}
                onClick={() => mark("false alarm")}>Mark false alarm</button>
      </div>
      <div className="panel scroll">
        <table>
          <thead>
            <tr>
              <th>
                <input type="checkbox" aria-label="Select all on this page" style={{ width: 16 }}
                       checked={rows.length > 0 && picked.length === rows.length}
                       onChange={(e) => setPicked(e.target.checked ? rows.map((r) => r.id) : [])} />
              </th>
              <th>Time (UTC)</th><th>Source</th><th>Destination</th>
              <th>Likely type</th><th>Score</th><th>Status</th><th></th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td>
                  <input type="checkbox" aria-label={"Select alert " + row.id} style={{ width: 16 }}
                         checked={picked.includes(row.id)} onChange={() => toggle(row.id)} />
                </td>
                <td>{row.created_at}</td><td>{row.source}</td><td>{row.destination}</td>
                <td>{row.attack_type}</td>
                <td>{row.score.toFixed(2)}</td><td><Status value={row.status} /></td>
                <td><a href={"#alerts/" + row.id}>Review</a></td>
              </tr>
            ))}
          </tbody>
        </table>
        {data && rows.length === 0 && <p>No alerts match.</p>}
      </div>
      {data && (
        <p className="actions">
          <button className="outline" disabled={data.number <= 1}
                  onClick={() => setNumber(data.number - 1)}>Newer</button>
          <span>Page {data.number} of {data.pages}</span>
          <button className="outline" disabled={data.number >= data.pages}
                  onClick={() => setNumber(data.number + 1)}>Older</button>
        </p>
      )}
    </>
  );
}

function Detail({ id }) {
  const [data, setData] = useState(null);
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api("/alerts/" + id).then(setData).catch((e) => setError(e.message));
  }, [id]);

  async function send(body) {
    try {
      setData(await api("/alerts/" + id, body));
      setError("");
      if (body.comment) setComment("");
    } catch (e) {
      setError(e.message);
    }
  }

  function addComment(event) {
    event.preventDefault();
    if (!comment.trim()) return setError("Write a comment first.");
    send({ comment });
  }

  if (!data) return <p className={error ? "error" : ""}>{error || "Loading..."}</p>;
  const { alert, comments } = data;

  return (
    <>
      <p><a href="#alerts">Back to all alerts</a></p>
      <h1>Alert {alert.id}</h1>
      <p className="soft">{alert.source} to {alert.destination}</p>
      <div className="panel">
        <p>Likely type: <strong>{alert.attack_type}</strong></p>
        <p>Created {alert.created_at} UTC. Score {alert.score.toFixed(2)}.{" "}
           <Status value={alert.status} /></p>
        <div className="actions">
          <button disabled={alert.status === "confirmed"}
                  onClick={() => send({ status: "confirmed" })}>Mark confirmed</button>
          <button className="outline" disabled={alert.status === "false alarm"}
                  onClick={() => send({ status: "false alarm" })}>Mark false alarm</button>
        </div>
      </div>
      <form className="panel" onSubmit={addComment} style={{ marginTop: 16 }}>
        <h2>Comments</h2>
        {comments.length === 0 && <p className="soft">No comments yet.</p>}
        {comments.map((note) => (
          <p key={note.id}>
            <strong>{note.author}</strong>{" "}
            <small className="soft">{note.created_at} UTC</small><br />{note.body}
          </p>
        ))}
        <label>
          New comment
          <textarea rows="3" maxLength="1000" value={comment} aria-invalid={!!error}
                    onChange={(e) => setComment(e.target.value)} />
          {error && <small className="error" role="alert">{error}</small>}
        </label>
        <button>Add comment</button>
      </form>
    </>
  );
}

export default function Alerts({ id }) {
  return id ? <Detail id={id} /> : <List />;
}