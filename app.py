from flask import Flask, render_template, request, redirect
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# ---------------------------
# MySQL Connection
# ---------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",   # XAMPP default
    database="bank_db"
)
cursor = db.cursor(dictionary=True)

# ---------------------------
# Routes
# ---------------------------

# Home Page - show all accounts
@app.route("/")
def index():
    cursor.execute("SELECT * FROM accounts")
    accounts = cursor.fetchall()
    return render_template("index.html", accounts=accounts)

# Create Account
@app.route("/create", methods=["GET", "POST"])
def create_account():
    if request.method == "POST":
        name = request.form["name"]
        if name.strip() == "":
            return "Invalid name"
        cursor.execute("INSERT INTO accounts (name, balance) VALUES (%s, %s)", (name, 0))
        db.commit()
        return redirect("/")
    return render_template("create_account.html")

# Deposit Money
@app.route("/deposit/<int:account_id>", methods=["GET", "POST"])
def deposit(account_id):
    if request.method == "POST":
        try:
            amount = float(request.form["amount"])
            cursor.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, account_id))
            cursor.execute(
                "INSERT INTO transactions (account_id, type, amount, date) VALUES (%s, %s, %s, %s)",
                (account_id, "Deposit", amount, datetime.now())
            )
            db.commit()
            return redirect("/")
        except:
            return "Invalid amount"
    return render_template("deposit.html", account_id=account_id)

# Withdraw Money
@app.route("/withdraw/<int:account_id>", methods=["GET", "POST"])
def withdraw(account_id):
    if request.method == "POST":
        try:
            amount = float(request.form["amount"])
            cursor.execute("SELECT balance FROM accounts WHERE id=%s", (account_id,))
            balance = cursor.fetchone()["balance"]
            if amount > balance:
                return "Insufficient balance"
            cursor.execute("UPDATE accounts SET balance = balance - %s WHERE id = %s", (amount, account_id))
            cursor.execute(
                "INSERT INTO transactions (account_id, type, amount, date) VALUES (%s, %s, %s, %s)",
                (account_id, "Withdraw", amount, datetime.now())
            )
            db.commit()
            return redirect("/")
        except:
            return "Invalid amount"
    return render_template("withdraw.html", account_id=account_id)

# Transaction History
@app.route("/history/<int:account_id>")
def history(account_id):
    cursor.execute("SELECT * FROM transactions WHERE account_id=%s ORDER BY date DESC", (account_id,))
    transactions = cursor.fetchall()
    return render_template("history.html", transactions=transactions)

# Run App
if __name__ == "__main__":
    app.run(debug=True)
