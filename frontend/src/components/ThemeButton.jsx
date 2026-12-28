const look = {
  display: "grid", placeItems: "center", width: 40, height: 40, padding: 0,
  borderColor: "var(--link)", background: "var(--panel)",
};

export default function ThemeButton({ theme, onToggle }) {
  const dark = theme === "dark";
  const label = dark ? "Switch to light mode" : "Switch to dark mode";

  return (
    <button className="theme" style={{ ...look, color: dark ? "#fbbf24" : "var(--link)" }}
            onClick={onToggle} aria-label={label} title={label}>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
           strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {dark ? (
          <>
            <circle cx="12" cy="12" r="4" />
            <path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19" />
          </>
        ) : (
          <path d="M21 13a9 9 0 1 1-10-10 7 7 0 0 0 10 10z" />
        )}
      </svg>
    </button>
  );
}