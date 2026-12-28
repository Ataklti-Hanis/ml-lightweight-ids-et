import { useEffect, useState } from "react";
import { api } from "../api";
import PasswordInput from "../components/PasswordInput";

const EMPTY = { username: "", password: "", confirm: "", role: "technician" };
const strong = (p) => p.length >= 12 && /[A-Za-z]/.test(p) && /\d/.test(p) && /[^A-Za-z0-9\s]/.test(p);
const RULE = "Use 12+ characters with a letter, a number and a symbol.";

export default function Team() {
  const [users, setUsers] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [resets, setResets] = useState({});
  const [notice, setNotice] = useState({ text: "", bad: false });

  useEffect(() => {
    api("/users").then((d) => setUsers(d.users))
      .catch((e) => setNotice({ text: e.message, bad: true }));
  }, []);

  const set = (key) => (value) => setForm((old) => ({ ...old, [key]: value }));

  async function send(body) {
    try {
      const data = await api("/users", body);
      setUsers(data.users);
      setNotice({ text: data.message, bad: false });
      return true;
    } catch (e) {
      setNotice({ text: e.message, bad: true });
      return false;
    }
  }

  async function add(event) {
    event.preventDefault();
    if (!strong(form.password)) return setNotice({ text: RULE, bad: true });
    if (form.password !== form.confirm) {
      return setNotice({ text: "The passwords do not match.", bad: true });
    }
    if (await send({ ...form, action: "add" })) setForm(EMPTY);
  }

  async function reset(name) {
    const password = resets[name] || "";
    if (!strong(password)) return setNotice({ text: RULE, bad: true });
    if (await send({ action: "reset", username: name, password })) {
      setResets((old) => ({ ...old, [name]: "" }));
    }
  }

  return (
    <>
      <h1>Team</h1>
      <p className="soft">Add people and control who can sign in.</p>
      {notice.text && (
        <p role="alert" className={notice.bad ? "error" : ""}>{notice.text}</p>
      )}
      <form className="panel" onSubmit={add} noValidate>
        <h2>Add a user</h2>
        <label>Email
          <input type="email" value={form.username} onChange={(e) => set("username")(e.target.value)} />
        </label>
        <label>Password<PasswordInput value={form.password} onChange={set("password")} /></label>
        <p className="soft">{RULE}</p>
        <label>Confirm password<PasswordInput value={form.confirm} onChange={set("confirm")} /></label>
        <label>Role
          <select value={form.role} onChange={(e) => set("role")(e.target.value)}>
            <option>technician</option>
            <option>administrator</option>
          </select>
        </label>
        <button>Add user</button>
      </form>
      <div className="panel scroll" style={{ marginTop: 16 }}>
        <table>
          <thead>
            <tr><th>Email</th><th>Role</th><th>Status</th><th>New password</th><th>Access</th></tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.username}>
                <td>{u.username}</td>
                <td>{u.role}</td>
                <td>
                  <span className={"badge " + (u.off ? "confirmed" : "false")}>
                    {u.off ? "disabled" : "enabled"}
                  </span>
                </td>
                <td>
                  <div className="actions" style={{ flexWrap: "nowrap" }}>
                    <PasswordInput label={"New password for " + u.username}
                                   value={resets[u.username] || ""}
                                   onChange={(v) => setResets((old) => ({ ...old, [u.username]: v }))} />
                    <button className="outline" onClick={() => reset(u.username)}>Reset</button>
                  </div>
                </td>
                <td>
                  <button className="outline"
                          onClick={() => send({ action: u.off ? "enable" : "disable", username: u.username })}>
                    {u.off ? "Enable" : "Disable"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}