from flask import Blueprint, abort, redirect, request, session

from database import (add_comment, count_alerts, get_alert, list_alerts,
                      list_comments, set_status)
from layout import page

alerts = Blueprint("alerts", __name__)
SIZE = 25

LIST = """
<h1>Alerts</h1>
<p class="lead">{{ total }} alerts, newest first.</p>
<div class="card">
{% if rows %}
<div class="scroll"><table>
  <tr><th>Time (UTC)</th><th>Source</th><th>Destination</th><th>Model score</th><th>Status</th><th></th></tr>
  {% for row in rows %}
  <tr><td>{{ row.created_at }}</td><td>{{ row.source }}</td><td>{{ row.destination }}</td>
      <td><span class="meter"><i style="width: {{ (row.score * 100)|round|int }}%"></i></span>{{ "%.2f"|format(row.score) }}</td>
      <td><span class="badge">{{ row.status }}</span></td>
      <td><a href="/alerts/{{ row.id }}">Review</a></td></tr>
  {% endfor %}
</table></div>
<div class="pages">
  {% if number > 1 %}<a href="?p={{ number - 1 }}">Newer alerts</a>{% endif %}
  <span>Page {{ number }} of {{ last }}</span>
  {% if number < last %}<a href="?p={{ number + 1 }}">Older alerts</a>{% endif %}
</div>
{% else %}
<p>No alerts yet. <a href="/upload">Upload a flow file</a> to check it.</p>
{% endif %}
</div>
"""

DETAIL = """
<p><a href="/alerts">Back to all alerts</a></p>
<h1>Alert {{ alert.id }}</h1>
<p class="lead">{{ alert.source }} to {{ alert.destination }}</p>
<div class="card">
  <p>Created {{ alert.created_at }} UTC. Model score {{ "%.2f"|format(alert.score) }}.
     Status: <span class="badge">{{ alert.status }}</span></p>
  <form method="post">
    <input type="hidden" name="token" value="{{ session.token }}">
    <button name="status" value="confirmed">Mark confirmed</button>
    <button name="status" value="false alarm">Mark false alarm</button>
  </form>
</div>
<div class="card">
  <h2>Comments</h2>
  {% for note in comments %}
  <p><strong>{{ note.author }}</strong>, {{ note.created_at }} UTC<br>{{ note.body }}</p>
  {% else %}<p>No comments yet.</p>{% endfor %}
  <form method="post">
    <input type="hidden" name="token" value="{{ session.token }}">
    <label>New comment
      <textarea name="comment" rows="3" maxlength="1000" required
                style="display:block; width:100%; padding:10px; font:inherit"></textarea>
    </label>
    <button>Add comment</button>
  </form>
</div>
"""


@alerts.route("/alerts")
def show_alerts():
    if "username" not in session:
        return redirect("/login")
    total = count_alerts()
    last = max(1, (total + SIZE - 1) // SIZE)
    number = min(max(1, request.args.get("p", 1, type=int)), last)
    return page("Alerts", LIST, rows=list_alerts(number, SIZE),
                total=total, number=number, last=last)


@alerts.route("/alerts/<int:alert_id>", methods=["GET", "POST"])
def review(alert_id):
    if "username" not in session:
        return redirect("/login")
    alert = get_alert(alert_id)
    if alert is None:
        abort(404)
    if request.method == "POST":
        status = request.form.get("status")
        comment = request.form.get("comment", "").strip()
        if status in ("confirmed", "false alarm"):
            set_status(alert_id, status)
        if comment:
            add_comment(alert_id, session["username"], comment[:1000])
        return redirect(f"/alerts/{alert_id}", code=303)
    return page("Review alert", DETAIL, alert=alert, comments=list_comments(alert_id))