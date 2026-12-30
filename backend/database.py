import sqlite3

from werkzeug.security import generate_password_hash


def connect():
    db = sqlite3.connect("ids.db")
    db.row_factory = sqlite3.Row
    return db


def run(sql, values=()):
    """Run one SQL command and return any rows."""
    db = connect()
    try:
        with db:
            return db.execute(sql, values).fetchall()
    finally:
        db.close()


def create_tables():
    run("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY,
        source TEXT NOT NULL,
        destination TEXT NOT NULL,
        score REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'new',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    run("""CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY,
        alert_id INTEGER NOT NULL,
        author TEXT NOT NULL,
        body TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    # Add newer columns to an existing database without losing data.
    existing = [row["name"] for row in run("PRAGMA table_info(alerts)")]
    columns = (("attack_type", "'unknown'"), ("details", "'[]'"), ("features", "''"))
    for column, default in columns:
        if column not in existing:
            run(f"ALTER TABLE alerts ADD COLUMN {column} TEXT NOT NULL DEFAULT {default}")


def add_user(username, password, role):
    try:
        run("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, generate_password_hash(password), role))
        return True
    except sqlite3.IntegrityError:
        return False


def find_user(username):
    rows = run("SELECT * FROM users WHERE username = ?", (username,))
    return rows[0] if rows else None


def add_alerts(alerts):
    db = connect()
    with db:
        db.executemany("""INSERT INTO alerts
                          (source, destination, score, attack_type, details, features)
                          VALUES (?, ?, ?, ?, ?, ?)""", alerts)
    db.close()


def count_alerts(status=None):
    if status:
        return run("SELECT COUNT(*) FROM alerts WHERE status = ?", (status,))[0][0]
    return run("SELECT COUNT(*) FROM alerts")[0][0]


def list_alerts(number, size):
    return run("SELECT * FROM alerts ORDER BY id DESC LIMIT ? OFFSET ?",
               (size, (number - 1) * size))


def get_alert(alert_id):
    rows = run("SELECT * FROM alerts WHERE id = ?", (alert_id,))
    return rows[0] if rows else None


def set_status(alert_id, status):
    run("UPDATE alerts SET status = ? WHERE id = ?", (status, alert_id))


def add_comment(alert_id, author, body):
    run("INSERT INTO comments (alert_id, author, body) VALUES (?, ?, ?)",
        (alert_id, author, body))


def list_comments(alert_id):
    return run("SELECT * FROM comments WHERE alert_id = ? ORDER BY id", (alert_id,))