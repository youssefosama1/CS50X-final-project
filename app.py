# necessary libraries
import os
from cs50 import SQL
from flask import Flask, redirect, render_template, request, session, render_template_string, flash, url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
from functions import usd, login_required

# configure application
app = Flask(__name__)

# configure session to use filesystem
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'
app.config["SESSION_FILE_DIR"] = os.path.join(os.getcwd(), 'flask_session') # ChatGPT
Session(app)

# configure CS50 to use SQLite
db = SQL("sqlite:///wallet.db")



@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":

        # check for errors
        username = request.form.get("username")
        if not username:
            return render_template_string("<h1>Apology: Please provide a username.</h1>")
        usernames = db.execute("SELECT username FROM users WHERE username = ?", username)
        if len(usernames) > 0:
            return render_template_string("<h1>Apology: username already taken.</h1>")
        if not request.form.get("password"):
            return render_template_string("<h1>Apology: Please provide a password.</h1>")
        if not request.form.get("confirmation"):
            return render_template_string("<h1>Apology: Please confirm your password.</h1>")
        if request.form.get("password") != request.form.get("confirmation"):
            return render_template_string("<h1>Apology: passwords do not match.</h1>")

        # generate hashed password and insert the user
        password = request.form.get("password")
        hash = generate_password_hash(password)
        db.execute("INSERT INTO users (username, hash, cash) VALUES(?, ?, ?)", username, hash, 0.0)

        # start a session
        session["user_id"] = db.execute("SELECT id FROM users WHERE username = ?", username)[0]["id"]
        return redirect("/")

    else:
        return render_template("register.html")


@app.route("/")
@login_required
def index():

    # display homepage
    id = session.get("user_id")
    data = db.execute("SELECT username, cash FROM users WHERE id = ?", id)
    return render_template("index.html", data=data[0], usd=usd)


@app.route("/login", methods=["GET","POST"])
def login():
    # check for errors
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username:
            return render_template_string("<h1>Apology: Please provide a username.</h1>")

        if not password:
            return render_template_string("<h1>Apology: Please provide a password.</h1>")

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1:
            return render_template_string("<h1>Apology: Invalid username.</h1>")

        hash = rows[0]["hash"]
        if not check_password_hash(hash, password):
            return render_template_string("<h1>Apology: Incorrect password.</h1>")

        # log the user in
        session["user_id"] = rows[0]["id"]
        return redirect("/")

    else:
        return render_template("login.html")

@app.route("/logout")
@login_required
def logout():

    session.clear()

    return redirect("/login")


@app.route("/history", methods=["GET", "POST"])
@login_required
def history():
    # get transaction history
    username = db.execute("SELECT username FROM users WHERE id = ?", session.get("user_id"))[0]["username"]
    if request.method == "POST":
        input = request.form.get("input")
        print(input)
        query = db.execute("SELECT * FROM transactions WHERE date LIKE ? OR type LIKE ? OR cash LIKE ? OR other LIKE ? AND username = ? ORDER BY id DESC", input, input, input, input, username)
        print(query)
        return render_template("history.html", transactions=query, usd=usd)

    else:
        transactions = db.execute("SELECT * FROM transactions WHERE username = ? ORDER BY id DESC", username)
        return render_template("history.html", transactions=transactions, usd=usd)


@app.route("/add_cash", methods=["GET", "POST"])
@login_required
def add_cash():

    if request.method == "POST":
        cash = request.form.get("cash")
        # check for errors
        if not cash:
            return render_template_string("<h1>Apology: Please provide the amount of cash.</h1>")
        try:
            cash = float(cash)
        except ValueError:
             return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")
        if cash <= 0:
            return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")


        # add cash
        username = db.execute("SELECT username FROM users WHERE id = ?", session.get("user_id"))[0]["username"]
        db.execute("UPDATE users SET cash = cash + ? WHERE username = ?", cash, username)
        db.execute("INSERT INTO transactions (username, type, other, cash, date) VALUES(?, ?, ?, ?, ?)", username, "added", "your account", cash, datetime.now())
        return redirect("/")

    else:
        return render_template("add_cash.html")



@app.route("/transfer", methods=["GET", "POST"])
@login_required
def transfer():
    if request.method == "POST":

        username2 = request.form.get("username")
        cash = request.form.get("cash")
        rows = db.execute("SELECT * FROM users WHERE username = ?", username2)

        # check for errors
        if not username2:
            return render_template_string("<h1>Apology: Please provide a username.</h1>")
        if not cash:
            return render_template_string("<h1>Apology: Please provide the amount of cash.</h1>")
        if len(rows) != 1:
            return render_template_string("<h1>Apology: Username not found</h1>")
        try:
            cash = float(cash)
        except ValueError:
             return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")
        if cash <= 0:
            return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")
        if cash > db.execute("SELECT cash FROM users WHERE id = ?", session.get("user_id"))[0]["cash"]:
            return render_template_string("<h1>Apology: Not enough cash.</h1>")

        # record the transaction for the sender
        username = db.execute("SELECT username FROM users WHERE id = ?", session.get("user_id"))[0]["username"]
        db.execute("UPDATE users SET cash = cash - ? WHERE id = ?", cash, session.get("user_id"))
        db.execute("INSERT INTO transactions (username, type, other, cash, date) VALUES(?, ?, ?, ?, ?)", username, "transfered", username2, cash, datetime.now())

        # record the transaction for the reciever
        db.execute("UPDATE users SET cash = cash + ? WHERE username = ?", cash, username2)
        db.execute("INSERT INTO transactions (username, type, other, cash, date) VALUES(?, ?, ?, ?, ?)", username2, "received", username, cash, datetime.now())

        return redirect("/")


    else:
        return render_template("transfer.html")


@app.route("/withdraw", methods=["GET", "POST"])
@login_required
def withdraw():

    if request.method == "POST":
        cash = request.form.get("cash")
        username = db.execute("SELECT username FROM users WHERE id = ?", session.get("user_id"))[0]["username"]
        # check for errors
        if not cash:
            return render_template_string("<h1>Apology: Please provide the amount of cash.</h1>")
        try:
            cash = float(cash)
        except ValueError:
             return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")
        if cash <= 0:
            return render_template_string("<h1>Apology: Invalid amount of cash.</h1>")
        if cash > db.execute("SELECT cash FROM users WHERE id = ?", session.get("user_id"))[0]["cash"]:
            return render_template_string("<h1>Apology: Not enough cash.</h1>")

        # make and record the transaction
        db.execute("UPDATE users SET cash = cash - ? WHERE id = ?", cash, session.get("user_id"))
        db.execute("INSERT INTO transactions (username, type, other, cash, date) VALUES(?, ?, ?, ?, ?)", username, "withdrew", "your account", cash, datetime.now())
        return redirect("/")

    else:
        return render_template("withdraw.html")


