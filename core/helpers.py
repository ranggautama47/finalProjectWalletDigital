from functools import wraps
from flask import redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from core import models

# =========================
# PASSWORD
# =========================

def hash_password(password):
    return generate_password_hash(password)

def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)

# =========================
# LOGIN DECORATOR
# =========================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function



# =========================
# admin decorator
# =========================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            return redirect("/login")

        user = models.get_user_by_id(session["user_id"])[0]

        if user["role"] != "admin":
            return redirect("/")

        return f(*args, **kwargs)

    return decorated_function
