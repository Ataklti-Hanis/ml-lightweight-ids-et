import { useEffect, useState } from "react";
import { api } from "./api";
import Layout from "./components/Layout";
import ThemeButton from "./components/ThemeButton";
import Account from "./pages/Account";
import Alerts from "./pages/Alerts";
import Login from "./pages/Login";
import Model from "./pages/Model";
import Overview from "./pages/Overview";
import Reports from "./pages/Reports";
import Team from "./pages/Team";
import Upload from "./pages/Upload";

const systemTheme = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
const currentPage = () => window.location.hash.slice(1) || "overview";
const PAGES = { overview: Overview, upload: Upload, alerts: Alerts, reports: Reports,
                team: Team, model: Model, account: Account };

export default function App() {
  const [user, setUser] = useState(undefined);
  const [route, setRoute] = useState(currentPage);
  const [theme, setTheme] = useState(localStorage.getItem("theme") || systemTheme);
  const [page, id] = route.split("/");
  const Page = PAGES[page];

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("theme", theme);
  }, [theme]);

  useEffect(() => {
    api("/me").then((data) => setUser(data.user)).catch(() => setUser(null));
    const change = () => setRoute(currentPage());
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);

  async function signOut() {
    await api("/logout", {});
    window.location.hash = "";
    setUser(null);
  }

  return (
    <>
      <ThemeButton theme={theme} onToggle={() => setTheme(theme === "dark" ? "light" : "dark")} />
      {user === undefined && <p className="center">Loading...</p>}
      {user === null && <Login onLogin={setUser} />}
      {user && (
        <Layout user={user} page={page} onSignOut={signOut}>
          {Page ? <Page key={route} id={id} /> : <p>Page not found.</p>}
        </Layout>
      )}
    </>
  );
}