import secrets
import time
from datetime import date
from functools import wraps
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash

from adapt import adapt
from database import (add_alerts, add_comment, count_alerts, create_tables, find_user,
                      get_alert, list_alerts, list_comments, run, set_status)
from detector import detect
from users import change_user, is_disabled, list_users

KEY = Path("secret.key")
if not KEY.exists():
    KEY.write_text(secrets.token_hex(32))

app = Flask(__name__)
app.secret_key = KEY.read_text()
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
app.register_blueprint(adapt)
create_tables()
FAILED = {}  # email -> (failed attempts, time of the last one)
SIZE = 25


@app.before_request
def check_request():
    if request.method == "POST" and request.headers.get("X-Requested-With") != "ids":
        return jsonify(error="Request refused."), 400


@app.errorhandler(413)
def too_large(error):
    return jsonify(error="The file is larger than 20 MB."), 413


def current_user():
    email = session.get("username")
    if email and not is_disabled(email):
        return {"email": email, "role": session["role"]}
    return None


def signed_in(view):
    """Allow a route only for a signed-in user."""
    @wraps(view)
    def checked(*args, **kwargs):
        if not current_user():
            return jsonify(error="Please sign in again."), 401
        return view(*args, **kwargs)
    return checked


@app.get("/api/me")
def me():
    return jsonify(user=current_user())


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    count, last = FAILED.get(email, (0, 0))
    if time.time() - last > 300:
        count = 0
    if count >= 5:
        return jsonify(error="Too many attempts. Wait 5 minutes."), 429
    user = find_user(email)
    if (user and not is_disabled(email)
            and check_password_hash(user["password_hash"], str(data.get("password", "")))):
        FAILED.pop(email, None)
        session.clear()
        session["username"] = user["username"]
        session["role"] = user["role"]
        return jsonify(user=current_user())
    FAILED[email] = (count + 1, time.time())
    return jsonify(error="Wrong email or password, or the account is disabled."), 401


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(user=None)


@app.get("/api/overview")
@signed_in
def overview():
    return jsonify(new=count_alerts("new"), total=count_alerts(),
                   latest=[dict(row) for row in list_alerts(1, 5)])


@app.post("/api/upload")
@signed_in
def upload():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".csv"):
        return jsonify(error="Choose a .csv file."), 400
    try:
        data = pd.read_csv(file)
        if data.empty:
            return jsonify(error="The file has no records."), 400
        found = detect(data)
    except ValueError as error:
        return jsonify(error=f"This file could not be checked. {error}"), 400
    add_alerts(found)
    return jsonify(checked=len(data), alerts=len(found))


@app.get("/api/alerts")
@signed_in
def alerts():
    total = count_alerts()
    pages = max(1, (total + SIZE - 1) // SIZE)
    number = min(max(1, request.args.get("p", 1, type=int)), pages)
    return jsonify(total=total, pages=pages, number=number,
                   rows=[dict(row) for row in list_alerts(number, SIZE)])


@app.route("/api/alerts/<int:alert_id>", methods=["GET", "POST"])
@signed_in
def alert_detail(alert_id):
    if not get_alert(alert_id):
        return jsonify(error="That alert does not exist."), 404
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        status = data.get("status")
        comment = str(data.get("comment", "")).strip()
        if status in ("confirmed", "false alarm"):
            set_status(alert_id, status)
        if comment:
            add_comment(alert_id, session["username"], comment[:1000])
    return jsonify(alert=dict(get_alert(alert_id)),
                   comments=[dict(row) for row in list_comments(alert_id)])


@app.get("/api/report")
@signed_in
def report():
    start, end = request.args.get("start", ""), request.args.get("end", "")
    try:
        if date.fromisoformat(start) > date.fromisoformat(end):
            return jsonify(error="The start date must not be after the end date."), 400
    except ValueError:
        return jsonify(error="Enter both dates."), 400

    def count_by(column):  # column is always a fixed word from our code
        rows = run(f"""SELECT {column} AS name, COUNT(*) AS number FROM alerts
                       WHERE date(created_at) BETWEEN ? AND ?
                       GROUP BY {column} ORDER BY number DESC LIMIT 10""", (start, end))
        return [dict(row) for row in rows]

    statuses = count_by("status")
    return jsonify(total=sum(s["number"] for s in statuses), statuses=statuses,
                   sources=count_by("source"), destinations=count_by("destination"))


@app.route("/api/users", methods=["GET", "POST"])
@signed_in
def team():
    if session["role"] != "administrator":
        return jsonify(error="Only an administrator can do this."), 403
    message = ""
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        ok, message = change_user(data, session["username"])
        if not ok:
            return jsonify(error=message), 400
    return jsonify(users=list_users(), message=message)


if __name__ == "__main__":
    app.run(debug=True)