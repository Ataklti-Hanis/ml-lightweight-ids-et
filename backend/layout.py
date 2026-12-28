import secrets

from flask import render_template_string, session

HEAD = """
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | Network IDS</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root { --bg:#090d18; --panel:#121829; --field:#0d1322; --line:#26304a; --text:#e8ecf8;
          --soft:#94a0bd; --accent:#6d5df6; --cyan:#35d6e6; }
  * { box-sizing:border-box; }
  body { margin:0; min-height:100vh; font:15px/1.6 Inter,"Segoe UI",sans-serif; color:var(--text);
         background:radial-gradient(900px 500px at 80% -10%, #23205a, transparent), var(--bg);
         color-scheme:dark; }
  h1 { font-size:2rem; line-height:1.2; letter-spacing:-.03em; margin:0 0 4px; }
  h2 { font-size:1.05rem; margin:0 0 16px; }
  a { color:var(--cyan); }
  .lead { color:var(--soft); margin:0 0 28px; }
  .shell { display:grid; grid-template-columns:240px minmax(0,1fr); min-height:100vh; }
  aside { position:sticky; top:0; height:100vh; display:flex; flex-direction:column; gap:6px;
          padding:24px 14px; background:#0c1120cc; border-right:1px solid var(--line); overflow-y:auto; }
  .brand { font-weight:700; font-size:1.15rem; padding:0 12px 24px; }
  .brand span { color:var(--cyan); }
  aside a { color:var(--soft); text-decoration:none; padding:10px 14px; border-radius:12px; font-weight:500; }
  aside a:hover, aside a.active { color:white; background:#6d5df62e; }
  aside a.active { box-shadow:inset 0 0 0 1px #6d5df680; }
  aside form { margin-top:auto; }
  .who { display:block; color:var(--soft); font-size:.8rem; overflow-wrap:anywhere; padding:0 6px 10px; }
  main { padding:44px clamp(18px,4vw,56px); width:100%; max-width:1160px; }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:18px; padding:26px;
          margin-bottom:20px; box-shadow:0 18px 40px #0005; }
  .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; margin-bottom:20px; }
  .stats .card { margin:0; color:var(--soft); }
  .stats strong { display:block; color:var(--text); font-size:2.5rem; line-height:1.2; }
  .stats .warn { border-color:#f2a63b80; }
  .stats .warn strong { color:#f7bd63; }
  label { display:block; margin-bottom:16px; font-weight:500; }
  input, select, textarea { display:block; width:100%; margin-top:6px; padding:12px 14px; font:inherit;
          color:var(--text); background:var(--field); border:1px solid var(--line); border-radius:12px; }
  input:focus, select:focus, textarea:focus { outline:2px solid var(--accent); border-color:transparent; }
  input:user-invalid { border-color:#f26d78; }
  button, .button { display:inline-block; border:0; border-radius:12px; padding:11px 20px; font:inherit;
          font-weight:600; color:white; text-decoration:none; cursor:pointer;
          background:linear-gradient(120deg,#6d5df6,#4a7df0); }
  button:hover, .button:hover { filter:brightness(1.15); }
  button:disabled { opacity:.5; cursor:wait; }
  aside button { width:100%; background:transparent; border:1px solid var(--line); }
  .show { background:none; padding:4px 0; color:var(--cyan); font-size:.85rem; }
  .rules { list-style:none; padding:0; margin:-8px 0 16px; font-size:.85rem; color:var(--soft); }
  .rules .ok { color:#5fdc9a; }
  .drop { border:2px dashed var(--line); border-radius:16px; padding:34px; margin-bottom:18px; }
  .message { padding:12px 16px; border-radius:12px; border:1px solid; }
  .success { background:#14352a; border-color:#2f8f63; }
  .error { background:#3a1a24; border-color:#b8465a; }
  .scroll { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; }
  th, td { text-align:left; padding:13px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }
  th { color:var(--soft); font-size:.82rem; font-weight:500; }
  .meter { display:inline-block; width:80px; height:7px; background:#222b45; border-radius:4px; margin-right:8px; }
  .meter i { display:block; height:100%; border-radius:4px; background:linear-gradient(90deg,#f2a63b,#f26d78); }
  .badge { border:1px solid var(--line); background:#6d5df626; border-radius:20px; padding:3px 12px; font-size:.82rem; }
  .pages { display:flex; gap:14px; margin-top:18px; }
  .login { min-height:100vh; display:grid; place-items:center; padding:20px; }
  .login form { width:100%; max-width:420px; padding:36px; }
  .login .brand { padding:0 0 20px; }
  .login form > button:last-child { width:100%; }
  :focus-visible { outline:3px solid var(--cyan); outline-offset:2px; }
  @media (max-width:760px) {
    .shell { display:block; }
    aside { position:static; height:auto; flex-direction:row; flex-wrap:wrap; }
    aside .brand { width:100%; padding-bottom:8px; }
    .who { display:none; }
  }
</style>
<body>
{% if session.username %}
<div class="shell">
<aside>
  <div class="brand">Network <span>IDS</span></div>
  {% set links = [("/", "Overview"), ("/upload", "Upload flows"), ("/alerts", "Alerts"), ("/reports", "Reports")] %}
  {% if session.role == "administrator" %}{% set links = links + [("/users", "Team")] %}{% endif %}
  {% for link, name in links %}
  <a href="{{ link }}" {% if request.path == link %}class="active" aria-current="page"{% endif %}>{{ name }}</a>
  {% endfor %}
  <form method="post" action="/logout">
    <span class="who">{{ session.username }}<br>{{ session.role }}</span>
    <input type="hidden" name="token" value="{{ session.token }}">
    <button>Sign out</button>
  </form>
</aside>
<main>
{% endif %}
"""

FOOT = """
{% if session.username %}</main></div>{% endif %}
<script>
  // Show or hide password
  document.querySelectorAll("[data-toggle], [data-rules]").forEach(input => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "show";
    button.textContent = "Show password";
    button.onclick = () => {
      input.type = input.type === "password" ? "text" : "password";
      button.textContent = input.type === "password" ? "Show password" : "Hide password";
    };
    input.closest("label").after(button);
  });
  // Live password checklist
  const checks = [["12 or more characters", v => v.length >= 12], ["A letter", v => /[A-Za-z]/.test(v)],
                  ["A number", v => /[0-9]/.test(v)], ["A symbol", v => /[^A-Za-z0-9\\s]/.test(v)]];
  document.querySelectorAll("[data-rules]").forEach(input => {
    const list = document.createElement("ul");
    list.className = "rules";
    const update = () => {
      list.innerHTML = checks.map(([text, test]) =>
        `<li class="${test(input.value) ? "ok" : ""}">${test(input.value) ? "✓" : "○"} ${text}</li>`).join("");
      input.setCustomValidity(checks.every(([, test]) => test(input.value)) ? "" : "Complete all password rules.");
    };
    input.addEventListener("input", update);
    input.closest("label").nextElementSibling.after(list);
    update();
  });
</script>
</body></html>
"""


def page(title, body, **values):
    if "token" not in session:
        session["token"] = secrets.token_hex(16)
    return render_template_string(HEAD + body + FOOT, title=title, **values)