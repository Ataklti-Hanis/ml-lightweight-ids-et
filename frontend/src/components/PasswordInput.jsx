import { useState } from "react";

export default function PasswordInput({ value, onChange, label }) {
  const [show, setShow] = useState(false);
  const title = show ? "Hide password" : "Show password";

  return (
    <span style={{ position: "relative", display: "block" }}>
      <input
        type={show ? "text" : "password"}
        value={value}
        aria-label={label}
        autoComplete="new-password"
        style={{ paddingRight: 48 }}
        onChange={(e) => onChange(e.target.value)}
      />
      <button
        type="button"
        onClick={() => setShow(!show)}
        aria-label={title}
        title={title}
        style={{
          position: "absolute",
          right: 6,
          top: "50%",
          transform: "translateY(-50%)",
          padding: 6,
          display: "grid",
          background: "none",
          color: "var(--soft)",
        }}
      >
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z" />
          <circle cx="12" cy="12" r="3" />
          {show && <path d="M3 3l18 18" />}
        </svg>
      </button>
    </span>
  );
}
