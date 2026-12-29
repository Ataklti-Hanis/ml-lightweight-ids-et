import { useState } from "react";
import { api } from "../api";
import NetworkMap from "../components/NetworkMap";
import Forgot from "./Forgot";

const EMAIL = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$/;

const eyeStyle = {
  position: "absolute", right: 6, top: "50%", transform: "translateY(-50%)",
  display: "grid", placeItems: "center", width: 36, height: 36, padding: 0,
  background: "none", color: "var(--soft)",
};

function EyeButton({ show, onClick }) {
  const label = show ? "Hide password" : "Show password";

  return (
    <button type="button" style={eyeStyle} onClick={onClick} aria-label={label} title={label}>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
           strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z" />
        <circle cx="12" cy="12" r="3" />
        {show && <path d="M3 3l18 18" />}
      </svg>
    </button>
  );
}

export default function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  const [forgot, setForgot] = useState(false);

  async function submit(event) {
    event.preventDefault();
    const found = {};
    if (!EMAIL.test(email.trim())) found.email = "Enter a full email address.";
    if (!password) found.password = "Enter your password.";
    setErrors(found);
    if (Object.keys(found).length) return;
    setBusy(true);
    try {
      const data = await api("/login", { email, password });
      onLogin(data.user);
    } catch (error) {
      setErrors({ form: error.message });
      setBusy(false);
    }
  }

  return (
    <main className="hero">
      <section>
        <span className="chip">Machine learning network monitoring</span>
        <h1>Spot threats in your <em>network traffic</em></h1>
        <p className="soft">Upload flow records, review alerts and report what you find.</p>
        <NetworkMap />
      </section>
      {forgot ? <Forgot onBack={() => setForgot(false)} /> : (
        <form className="card" onSubmit={submit} noValidate>
          <h2>Sign in</h2>
          {errors.form && <p className="error" role="alert">{errors.form}</p>}
          <label>
            Email
            <input type="email" value={email} autoComplete="username"
                   aria-invalid={!!errors.email} onChange={(e) => setEmail(e.target.value)} />
            {errors.email && <small className="error">{errors.email}</small>}
          </label>
          <label htmlFor="password" style={{ marginBottom: 6 }}>Password</label>
          <div style={{ position: "relative", marginBottom: errors.password ? 0 : 12 }}>
            <input id="password" type={show ? "text" : "password"} value={password}
                   autoComplete="current-password" aria-invalid={!!errors.password}
                   style={{ marginTop: 0, paddingRight: 48 }}
                   onChange={(e) => setPassword(e.target.value)} />
            <EyeButton show={show} onClick={() => setShow(!show)} />
          </div>
          {errors.password && (
            <small className="error" style={{ marginBottom: 10 }}>{errors.password}</small>
          )}
          <button type="button" className="link" onClick={() => setForgot(true)}>
            Forgot password?
          </button>
          <button disabled={busy}>{busy ? "Signing in..." : "Sign in"}</button>
        </form>
      )}
    </main>
  );
}