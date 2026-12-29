from getpass import getpass

from werkzeug.security import generate_password_hash

from database import find_user, run
from validation import password_problem

print("Accounts:", [row["username"] for row in run("SELECT username FROM users")])
email = input("Email: ").strip().lower()
if not find_user(email):
    print("No account has that email.")
else:
    password = getpass("New password (hidden while typing): ")
    problem = password_problem(password)
    if problem:
        print(problem)
    else:
        run("UPDATE users SET password_hash = ? WHERE username = ?",
            (generate_password_hash(password), email))
        print("Password changed.")