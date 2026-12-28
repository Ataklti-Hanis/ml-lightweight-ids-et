from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, redirect, request, session

from database import run
from layout import page

reports = Blueprint("reports", __name__)

PAGE = """
<h1>Reports</h1>
<p class="lead">Summary of alerts created in a period (UTC dates).</p>
<form class="card" method="get">
  <label>From <input type="date" name="start" value="{{ start }}" required></label>
  <label>To <input type="date" name="end" value="{{ end }}" required></label>
  <button>Generate report</button>
</form>
{% if error %}<p class="message error" role="alert">{{ error }}</p>
{% elif not total %}<div class="card">No alerts in this period.</div>
{% else %}
<div class="stats">
  <div class="card"><strong>{{ total }}</strong>alerts</div>
  {% for row in statuses %}
  <div class="card"><strong>{{ row.number }}</strong>{{ row.status }}</div>
  {% endfor %}
</div>
{% for heading, rows in [("Top sources", sources), ("Top destinations", destinations)] %}
<div class="card">
  <h2>{{ heading }}</h2>
  <div class="scroll"><table>
    <tr><th>Address</th><th>Alerts</th></tr>
    {% for row in rows %}<tr><td>{{ row.name }}</td><td>{{ row.number }}</td></tr>{% endfor %}
  </table></div>
</div>
{% endfor %}
{% endif %}
"""


def top(column, period):
    # "column" is only ever a fixed word from our code, never user input.
    return run(f"""SELECT {column} AS name, COUNT(*) AS number FROM alerts
                   WHERE date(created_at) BETWEEN ? AND ?
                   GROUP BY {column} ORDER BY number DESC LIMIT 10""", period)


@reports.route("/reports")
def show_report():
    if "username" not in session:
        return redirect("/login")
    today = datetime.now(timezone.utc).date()
    start = request.args.get("start", str(today - timedelta(days=30)))
    end = request.args.get("end", str(today))
    values = {"start": start, "end": end, "error": "", "total": 0}
    try:
        if date.fromisoformat(start) > date.fromisoformat(end):
            values["error"] = "The start date must not be after the end date."
    except ValueError:
        values["error"] = "Enter both dates."
    if not values["error"]:
        period = (start, end)
        statuses = run("""SELECT status, COUNT(*) AS number FROM alerts
                          WHERE date(created_at) BETWEEN ? AND ?
                          GROUP BY status""", period)
        values.update(statuses=statuses,
                      total=sum(row["number"] for row in statuses),
                      sources=top("source", period),
                      destinations=top("destination", period))
    return page("Reports", PAGE, **values)