import csv
import io

from flask import Blueprint, Response, jsonify, request, session

from database import add_comment, get_alert, list_comments, run, set_status
from users import is_disabled

alerts_api = Blueprint("alerts_api", __name__)
SIZE = 25
STATUSES = ("new", "confirmed", "false alarm")


@alerts_api.before_request
def signed_in():
    name = session.get("username")
    if not name or is_disabled(name):
        return jsonify(error="Please sign in again."), 401


def filters():
    status = request.args.get("status", "")
    text = request.args.get("q", "").strip()
    sql, values = " WHERE 1=1", []
    if status in STATUSES:
        sql += " AND status = ?"
        values.append(status)
    if text:
        sql += " AND (source LIKE ? OR destination LIKE ?)"
        values += [f"%{text}%"] * 2
    return sql, values


@alerts_api.get("/api/alerts")
def alerts():
    where, values = filters()
    total = run("SELECT COUNT(*) FROM alerts" + where, values)[0][0]
    pages = max(1, (total + SIZE - 1) // SIZE)
    number = min(max(1, request.args.get("p", 1, type=int)), pages)
    rows = run("SELECT * FROM alerts" + where + " ORDER BY id DESC LIMIT ? OFFSET ?",
               values + [SIZE, (number - 1) * SIZE])
    return jsonify(total=total, pages=pages, number=number,
                   rows=[dict(row) for row in rows])


def safe(value):
    # Stops a spreadsheet from running a cell as a formula.
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


@alerts_api.get("/api/alerts/export")
def export():
    where, values = filters()
    columns = ["id", "created_at", "source", "destination", "attack_type", "score", "status"]
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(columns)
    for row in run("SELECT * FROM alerts" + where + " ORDER BY id DESC", values):
        writer.writerow([safe(row[c]) for c in columns])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=alerts.csv"})


@alerts_api.post("/api/alerts/bulk")
def bulk():
    data = request.get_json(silent=True) or {}
    ids, status = data.get("ids"), data.get("status")
    if (status not in ("confirmed", "false alarm") or not isinstance(ids, list)
            or not 0 < len(ids) <= SIZE or not all(isinstance(i, int) for i in ids)):
        return jsonify(error="Select alerts and a status."), 400
    for alert_id in ids:
        set_status(alert_id, status)
    return jsonify(changed=len(ids))


@alerts_api.route("/api/alerts/<int:alert_id>", methods=["GET", "POST"])
def detail(alert_id):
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