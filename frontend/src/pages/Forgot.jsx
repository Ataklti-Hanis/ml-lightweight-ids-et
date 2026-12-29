import { useState } from "react";
import { api } from "../api";
import PasswordInput from "../components/PasswordInput";

export default function Forgot({ onBack }) {
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [sent, setSent] = useState(false);
  const [notice, setNotice] = useState({ text: "", bad: false });

  async function submit(event) {
    event.preventDefault();
    if (sent && password !== confirm) {
      return setNotice({ text: "The passwords do not match.", bad: true });
    }
    try {
      const data = sent
        ? await api("/reset", { email, code: code.trim(), password })
        : await api("/forgot", { email });
      setNotice({ text: data.message, bad: false });
      if (sent) setTimeout(onBack, 2000);
      else setSent(true);
    } catch (e) {
      setNotice({ text: e.message, bad: true });
    }
  }

  return (
    <form className="card" onSubmit={submit} noValidate>
      <h2>Reset password</h2>
      {notice.text && <p role="alert" className={notice.bad ? "error" : ""}>{notice.text}</p>}
      <label>Email
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      </label>
      {sent && (
        <>
          <label>6-digit code
            <input inputMode="numeric" maxLength="6" value={code}
                   onChange={(e) => setCode(e.target.value)} />
          </label>
          <label>New password<PasswordInput value={password} onChange={setPassword} /></label>
          <p className="soft">12+ characters with a letter, a number and a symbol.</p>
          <label>Confirm password<PasswordInput value={confirm} onChange={setConfirm} /></label>
        </>
      )}
      <button type="button" className="link" onClick={onBack}>Back to sign in</button>
      <button>{sent ? "Change password" : "Send code"}</button>
    </form>
  );
}