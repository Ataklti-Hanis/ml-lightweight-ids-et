import { useEffect, useState } from "react";
import { api } from "../api";

function Features({ details }) {
  const rows = JSON.parse(details || "[]");

  return (
    <div className="panel scroll" style={{ marginTop: 16 }}>
      <h2>What the model looks at</h2>
      {rows.length === 0 ? (
        <p className="soft">Not recorded for this older alert.</p>
      ) : (
        <>
          <p className="soft">
            The model's most important features overall, with this flow's values.
            This does not prove why this flow was flagged.
          </p>
          <table>
            <thead><tr><th>Feature</th><th>This flow</th><th>Weight in model</th></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.name}>
                  <td>{r.name.replaceAll("_", " ").toLowerCase()}</td>
                  <td>{r.value === null ? "missing" : r.value.toLocaleString()}</td>
                  <td>{(r.weight * 100).toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default function AlertDetail({ id }) {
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
           <span className={"badge " + alert.status}>{alert.status}</span></p>
        <div className="actions">
          <button disabled={alert.status === "confirmed"}
                  onClick={() => send({ status: "confirmed" })}>Mark confirmed</button>
          <button className="outline" disabled={alert.status === "false alarm"}
                  onClick={() => send({ status: "false alarm" })}>Mark false alarm</button>
        </div>
      </div>
      <Features details={alert.details} />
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