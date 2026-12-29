import { useState } from "react";
import { api } from "../api";
import PasswordInput from "../components/PasswordInput";

const EMPTY = { current: "", password: "", confirm: "" };

export default function Account() {
  const [form, setForm] = useState(EMPTY);
  const [notice, setNotice] = useState({ text: "", bad: false });
  const set = (key) => (value) => setForm((old) => ({ ...old, [key]: value }));

  async function submit(event) {
    event.preventDefault();
    if (form.password !== form.confirm) {
      return setNotice({ text: "The passwords do not match.", bad: true });
    }
    try {
      const data = await api("/password", form);
      setForm(EMPTY);
      setNotice({ text: data.message, bad: false });
    } catch (e) {
      setNotice({ text: e.message, bad: true });
    }
  }

  return (
    <>
      <h1>Account</h1>
      <p className="soft">Change your password. Use 12+ characters with a letter, a number and a symbol.</p>
      <form className="panel" onSubmit={submit} noValidate>
        {notice.text && <p role="alert" className={notice.bad ? "error" : ""}>{notice.text}</p>}
        <label>Current password<PasswordInput value={form.current} onChange={set("current")} /></label>
        <label>New password<PasswordInput value={form.password} onChange={set("password")} /></label>
        <label>Confirm new password<PasswordInput value={form.confirm} onChange={set("confirm")} /></label>
        <button>Change password</button>
      </form>
    </>
  );
}