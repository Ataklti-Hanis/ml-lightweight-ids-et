import { useEffect, useState } from "react";
import { api } from "../api";

function Status({ value }) {
  // "false alarm" gets the classes "badge false alarm"
  return <span className={"badge " + value}>{value}</span>;
}

function List() {
  const [data, setData] = useState(null);
  const [number, setNumber] = useState(1);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/alerts?p=" + number).then(setData).catch((e) => setError(e.message));
  }, [number]);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!data) return <p>Loading...</p>;

  return (
    <>
      <h1>Alerts</h1>
      <p className="soft">{data.total} alerts, newest first.</p>
      <div className="panel scroll">
        {data.rows.length === 0 ? (
          <p>No alerts yet. <a href="#upload">Upload a flow file</a>.</p>
        ) : (
          <table>
            <thead>
              <tr><th>Time (UTC)</th><th>Source</th><th>Destination</th>
                  <th>Score</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {data.rows.map((row) => (
                <tr key={row.id}>
                  <td>{row.created_at}</td><td>{row.source}</td><td>{row.destination}</td>
                  <td>{row.score.toFixed(2)}</td><td><Status value={row.status} /></td>
                  <td><a href={"#alerts/" + row.id}>Review</a></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      <p className="actions">
        <button className="outline" disabled={data.number <= 1}
                onClick={() => setNumber(data.number - 1)}>Newer</button>
        <span>Page {data.number} of {data.pages}</span>
        <button className="outline" disabled={data.number >= data.pages}
                onClick={() => setNumber(data.number + 1)}>Older</button>
      </p>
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