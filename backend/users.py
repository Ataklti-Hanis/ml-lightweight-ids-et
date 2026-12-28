from werkzeug.security import generate_password_hash

from database import add_user, run
from validation import email_problem, password_problem

run("CREATE TABLE IF NOT EXISTS disabled_users (username TEXT PRIMARY KEY)")


def is_disabled(username):
    return bool(run("SELECT 1 FROM disabled_users WHERE username = ?", (username,)))


def list_users():
    rows = run("""SELECT username, role,
                  username IN (SELECT username FROM disabled_users) AS off
                  FROM users ORDER BY username""")
    return [dict(row) for row in rows]


def change_user(data, admin):
    """Return (worked, message)."""
    action = data.get("action")
    name = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if action == "add":
        name = name.lower()
        role = data.get("role")
        problem = email_problem(name) or password_problem(password)
        if problem or role not in ("technician", "administrator"):
            return False, problem or "Choose a role."
        if not add_user(name, password, role):
            return False, "That email already exists."
        return True, f"Added {name}."
    if action == "reset":
        problem = password_problem(password)
        if problem:
            return False, problem
        run("UPDATE users SET password_hash = ? WHERE username = ?",
            (generate_password_hash(password), name))
        return True, f"Password changed for {name}."
    if action == "disable" and name != admin:
        run("INSERT OR IGNORE INTO disabled_users VALUES (?)", (name,))
        return True, f"Disabled {name}."
    if action == "enable":
        run("DELETE FROM disabled_users WHERE username = ?", (name,))
        return True, f"Enabled {name}."
    return False, "That action is not allowed."