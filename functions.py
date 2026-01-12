from functools import wraps
from flask import redirect, session


def usd(value):
    return f"${value:,.2f}"

def login_required(f): # chatGPT
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

