const LINKS = [
  ["overview", "Overview"],
  ["upload", "Upload flows"],
  ["alerts", "Alerts"],
  ["reports", "Reports"],
];
const ADMIN = [["team", "Team"], ["model", "Model"]];

export default function Layout({ user, page, onSignOut, children }) {
  const admin = user.role === "administrator" ? ADMIN : [];
  const links = [...LINKS, ...admin, ["account", "Account"]];

  return (
    <>
      <header>
        <a href="#overview" className="brand">
          <span className="logo">ID</span>
          <span>NETWORK IDS<small>INTRUSION DETECTION</small></span>
        </a>
        <nav>
          {links.map(([id, name]) => (
            <a key={id} href={"#" + id} className={page === id ? "active" : ""}>{name}</a>
          ))}
        </nav>
        <div className="account">
          <small title={user.email}>{user.role}</small>
          <button className="outline" onClick={onSignOut}>Sign out</button>
        </div>
      </header>
      <main className="content">{children}</main>
    </>
  );
}