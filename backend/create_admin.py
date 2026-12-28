from database import add_user, create_tables
from validation import email_problem, password_problem

create_tables()
email = input("Admin email: ").strip().lower()
password = input("Admin password: ")
problem = email_problem(email) or password_problem(password)
if problem:
    print(problem)
elif add_user(email, password, "administrator"):
    print("Administrator created.")
else:
    print("That email already exists.")