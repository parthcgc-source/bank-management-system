from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "bank.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_no INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        balance REAL DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_no INTEGER,
        transaction_type TEXT,
        amount REAL,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["POST"])
def create_account():
    try:
        data = request.get_json()
        acc_no = int(data["account_no"])
        name = data["name"].strip()
        balance = float(data["balance"])

        if name == "":
            return jsonify({"success": False, "message": "Name is required"})
        if balance < 0:
            return jsonify({"success": False, "message": "Initial balance cannot be negative"})

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO accounts (account_no, name, balance) VALUES (?, ?, ?)",
            (acc_no, name, balance)
        )

        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Account created successfully"})

    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "Account number already exists"})
    except (ValueError, TypeError, KeyError):
        return jsonify({"success": False, "message": "Invalid input"})


@app.route("/account/<int:acc_no>", methods=["GET"])
def view_account(acc_no):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM accounts WHERE account_no = ?", (acc_no,))
    account = cursor.fetchone()
    conn.close()

    if account:
        return jsonify({
            "success": True,
            "account_no": account["account_no"],
            "name": account["name"],
            "balance": account["balance"]
        })
    else:
        return jsonify({"success": False, "message": "Account not found"})


@app.route("/deposit", methods=["POST"])
def deposit():
    try:
        data = request.get_json()
        acc_no = int(data["account_no"])
        amount = float(data["amount"])

        if amount <= 0:
            return jsonify({"success": False, "message": "Amount must be greater than 0"})

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT balance FROM accounts WHERE account_no = ?", (acc_no,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            return jsonify({"success": False, "message": "Account not found"})

        new_balance = row["balance"] + amount

        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_no = ?",
            (new_balance, acc_no)
        )

        cursor.execute(
            "INSERT INTO transactions (account_no, transaction_type, amount, date) VALUES (?, ?, ?, ?)",
            (acc_no, "Deposit", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Money deposited successfully",
            "new_balance": new_balance
        })

    except (ValueError, TypeError, KeyError):
        return jsonify({"success": False, "message": "Invalid input"})


@app.route("/withdraw", methods=["POST"])
def withdraw():
    try:
        data = request.get_json()
        acc_no = int(data["account_no"])
        amount = float(data["amount"])

        if amount <= 0:
            return jsonify({"success": False, "message": "Amount must be greater than 0"})

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT balance FROM accounts WHERE account_no = ?", (acc_no,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            return jsonify({"success": False, "message": "Account not found"})

        if amount > row["balance"]:
            conn.close()
            return jsonify({"success": False, "message": "Insufficient balance"})

        new_balance = row["balance"] - amount

        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_no = ?",
            (new_balance, acc_no)
        )

        cursor.execute(
            "INSERT INTO transactions (account_no, transaction_type, amount, date) VALUES (?, ?, ?, ?)",
            (acc_no, "Withdraw", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Money withdrawn successfully",
            "new_balance": new_balance
        })

    except (ValueError, TypeError, KeyError):
        return jsonify({"success": False, "message": "Invalid input"})


@app.route("/transactions/<int:acc_no>", methods=["GET"])
def view_transactions(acc_no):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM transactions WHERE account_no = ? ORDER BY date DESC",
        (acc_no,)
    )
    rows = cursor.fetchall()
    conn.close()

    transactions = []
    for row in rows:
        transactions.append({
            "id": row["id"],
            "type": row["transaction_type"],
            "amount": row["amount"],
            "date": row["date"]
        })

    return jsonify({"success": True, "transactions": transactions})


@app.route("/delete", methods=["POST"])
def delete_account():
    try:
        data = request.get_json()
        acc_no = int(data["account_no"])

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM accounts WHERE account_no = ?", (acc_no,))
        account = cursor.fetchone()

        if not account:
            conn.close()
            return jsonify({"success": False, "message": "Account not found"})

        cursor.execute("DELETE FROM transactions WHERE account_no = ?", (acc_no,))
        cursor.execute("DELETE FROM accounts WHERE account_no = ?", (acc_no,))

        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Account deleted successfully"})

    except (ValueError, TypeError, KeyError):
        return jsonify({"success": False, "message": "Invalid input"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)