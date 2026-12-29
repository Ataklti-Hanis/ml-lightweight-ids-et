import os
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import find_user, run
from users import is_disabled
from validation import password_problem

account = Blueprint("account", __name__)
FAILED = {}  # email -> (wrong attempts, time of the last one)
CODES = {}   # email -> {"hash": ..., "made": ..., "tries": ...}


def save_password(email, password):
    run("UPDATE users SET password_hash = ? WHERE username = ?",
        (generate_password_hash(password), email))


def send_code(email, code):
    """Email the code, or print it in the server terminal during development."""
    host = os.environ.get("SMTP_HOST")
    if not host:
        print(f"\n*** Password reset code for {email}: {code} ***\n", flush=True)
        return
    message = EmailMessage()
    message["Subject"] = "Your Network IDS reset code"
    message["From"] = os.environ["SMTP_USER"]
    message["To"] = email
    message.set_content(f"Your reset code is {code}. It expires in 10 minutes.")
    with smtplib.SMTP(host, 587, timeout=15) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        server.send_message(message)


@account.post("/api/forgot")
def forgot():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    old = CODES.get(email)
    if (find_user(email) and not is_disabled(email)
            and (not old or time.time() - old["made"] > 60)):
        code = f"{secrets.randbelow(1_000_000):06d}"
        CODES[email] = {"hash": generate_password_hash(code),
                        "made": time.time(), "tries": 0}
        try:
            send_code(email, code)
        except (OSError, smtplib.SMTPException, KeyError) as error:
            print("Could not send the reset email:", error)
    # The same answer either way, so nobody can discover which emails exist.
    return jsonify(message="If that account exists, a code has been sent.")


@account.post("/api/reset")
def reset():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    problem = password_problem(password)
    if problem:
        return jsonify(error=problem), 400
    entry = CODES.get(email)
    if not entry or time.time() - entry["made"] > 600 or entry["tries"] >= 5:
        return jsonify(error="The code is wrong or expired. Request a new one."), 400
    entry["tries"] += 1
    if is_disabled(email) or not check_password_hash(entry["hash"], str(data.get("code", ""))):
        return jsonify(error="The code is wrong or expired. Request a new one."), 400
    save_password(email, password)
    CODES.pop(email, None)
    return jsonify(message="Password changed. You can sign in now.")


@account.post("/api/password")
def change_password():
    email = session.get("username")
    if not email or is_disabled(email):
        return jsonify(error="Please sign in again."), 401
    count, last = FAILED.get(email, (0, 0))
    if time.time() - last > 300:
        count = 0
    if count >= 5:
        return jsonify(error="Too many attempts. Wait 5 minutes."), 429
    data = request.get_json(silent=True) or {}
    old = str(data.get("current", ""))
    new = str(data.get("password", ""))
    if not check_password_hash(find_user(email)["password_hash"], old):
        FAILED[email] = (count + 1, time.time())
        return jsonify(error="The current password is wrong."), 400
    problem = password_problem(new)
    if not problem and new == old:
        problem = "The new password must be different."
    if problem:
        return jsonify(error=problem), 400
    save_password(email, new)
    FAILED.pop(email, None)
    return jsonify(message="Your password was changed.")