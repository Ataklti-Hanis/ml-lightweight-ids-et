import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")


def email_problem(email):
    if len(email) > 254 or not EMAIL.fullmatch(email):
        return "Enter a valid email address, such as name@example.com."
    return ""


def password_problem(password):
    if not 12 <= len(password) <= 128:
        return "The password must be 12 to 128 characters."
    if not re.search(r"[A-Za-z]", password):
        return "The password needs at least one letter."
    if not re.search(r"\d", password):
        return "The password needs at least one number."
    if not re.search(r"[^A-Za-z0-9\s]", password):
        return "The password needs at least one symbol, such as ! or #."
    return ""