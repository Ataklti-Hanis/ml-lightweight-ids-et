import pandas as pd
from flask import Blueprint, redirect, request, session

from database import add_alerts
from detector import detect
from layout import page

uploads = Blueprint("uploads", __name__)

PAGE = """
<h1>Upload flows</h1>
<p class="lead">Choose a NetFlow v2 CSV file, up to 20 MB.</p>
{% if message %}
<div class="message {{ kind }}" role="alert">{{ message }}
  {% if kind == "success" %}<a href="/alerts">View alerts</a>{% endif %}</div>
{% endif %}
<form class="card" method="post" enctype="multipart/form-data"
      onsubmit="send.disabled = true; send.textContent = 'Checking flows...';">
  <input type="hidden" name="token" value="{{ session.token }}">
  <label class="drop">Flow file <input type="file" name="file" accept=".csv" required></label>
  <button id="send">Upload and check</button>
</form>
"""


def check_file(file):
    if not file or not file.filename.lower().endswith(".csv"):
        return "error", "Choose a file that ends in .csv."
    try:
        data = pd.read_csv(file)
        if data.empty:
            return "error", "The file has no records."
        found = detect(data)
    except ValueError as error:
        return "error", f"This file could not be checked. {error}"
    add_alerts(found)
    return "success", f"Checked {len(data)} flows. Created {len(found)} alerts."


@uploads.route("/upload", methods=["GET", "POST"])
def upload():
    if "username" not in session:
        return redirect("/login")
    kind, message = "", ""
    if request.method == "POST":
        kind, message = check_file(request.files.get("file"))
    return page("Upload flows", PAGE, kind=kind, message=message)