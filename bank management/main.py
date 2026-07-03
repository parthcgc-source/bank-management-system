import sqlite3
from datetime import datetime

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("bank.db")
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


# ---------------- FUNCTIONS ---------------- #

def create_account():
    try:
        acc_no = int(input("Enter Account Number: "))
        name = input("Enter Name: ")
        balance = float(input("Enter Initial Balance: "))

        cursor.execute(
            "INSERT INTO accounts (account_no, name, balance) VALUES (?, ?, ?)",
            (acc_no, name, balance)
        )
        conn.commit()
        print(f"\n✅ Account created successfully for {name}")
    except ValueError:
        print("\n❌ Invalid input! Please enter correct values.")
    except sqlite3.IntegrityError:
        print("\n❌ Account number already exists!")


def view_account():
    acc_no = input("Enter Account Number: ")

    cursor.execute(
        "SELECT * FROM accounts WHERE account_no = ?", (acc_no,)
    )
    account = cursor.fetchone()

    if account:
        print("\n----- Account Details -----")
        print(f"Account No : {account[0]}")
        print(f"Name       : {account[1]}")
        print(f"Balance    : ₹{account[2]}")
    else:
        print("\n❌ Account not found!")


def deposit():
    try:
        acc_no = int(input("Enter Account Number: "))
        amount = float(input("Enter amount to deposit: "))

        if amount <= 0:
            print("\n❌ Amount must be greater than 0")
            return

        cursor.execute(
            "SELECT balance FROM accounts WHERE account_no = ?", (acc_no,)
        )
        result = cursor.fetchone()

        if result:
            new_balance = result[0] + amount
            cursor.execute(
                "UPDATE accounts SET balance = ? WHERE account_no = ?",
                (new_balance, acc_no)
            )
            cursor.execute("""
                INSERT INTO transactions 
                (account_no, transaction_type, amount, date) 
                VALUES (?, ?, ?, ?)
            """, (acc_no, "Deposit", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            conn.commit()
            print(f"\n✅ ₹{amount} deposited successfully!")
            print(f"New Balance: ₹{new_balance}")
        else:
            print("\n❌ Account not found!")
    except ValueError:
        print("\n❌ Invalid input!")


def withdraw():
    try:
        acc_no = int(input("Enter Account Number: "))
        amount = float(input("Enter amount to withdraw: "))

        if amount <= 0:
            print("\n❌ Amount must be greater than 0")
            return

        cursor.execute(
            "SELECT balance FROM accounts WHERE account_no = ?", (acc_no,)
        )
        result = cursor.fetchone()

        if result:
            if amount > result[0]:
                print("\n❌ Insufficient balance!")
                return

            new_balance = result[0] - amount
            cursor.execute(
                "UPDATE accounts SET balance = ? WHERE account_no = ?",
                (new_balance, acc_no)
            )
            cursor.execute("""
                INSERT INTO transactions 
                (account_no, transaction_type, amount, date) 
                VALUES (?, ?, ?, ?)
            """, (acc_no, "Withdraw", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            conn.commit()
            print(f"\n✅ ₹{amount} withdrawn successfully!")
            print(f"Remaining Balance: ₹{new_balance}")
        else:
            print("\n❌ Account not found!")
    except ValueError:
        print("\n❌ Invalid input!")


def view_transactions():
    acc_no = input("Enter Account Number: ")

    cursor.execute(
        "SELECT * FROM transactions WHERE account_no = ? ORDER BY date DESC", (acc_no,)
    )
    records = cursor.fetchall()

    if records:
        print(f"\n----- Transactions for Account {acc_no} -----")
        for row in records:
            print(f"ID: {row[0]} | {row[2]} | ₹{row[3]} | {row[4]}")
    else:
        print("\n❌ No transactions found!")


def delete_account():
    acc_no = input("Enter Account Number to delete: ")

    cursor.execute(
        "SELECT * FROM accounts WHERE account_no = ?", (acc_no,)
    )
    if cursor.fetchone():
        cursor.execute("DELETE FROM accounts WHERE account_no = ?", (acc_no,))
        cursor.execute("DELETE FROM transactions WHERE account_no = ?", (acc_no,))
        conn.commit()
        print(f"\n✅ Account {acc_no} deleted successfully!")
    else:
        print("\n❌ Account not found!")


# ---------------- MAIN MENU ---------------- #

def main():
    while True:
        print("\n========= BANK MANAGEMENT SYSTEM =========")
        print("1. Create Account")
        print("2. View Account")
        print("3. Deposit Money")
        print("4. Withdraw Money")
        print("5. View Transactions")
        print("6. Delete Account")
        print("7. Exit")

        choice = input("Enter your choice (1-7): ")

        if choice == "1":
            create_account()
        elif choice == "2":
            view_account()
        elif choice == "3":
            deposit()
        elif choice == "4":
            withdraw()
        elif choice == "5":
            view_transactions()
        elif choice == "6":
            delete_account()
        elif choice == "7":
            print("\n👋 Thank you for using Bank Management System!")
            conn.close()
            break
        else:
            print("\n❌ Invalid choice! Please try again.")


if __name__ == "__main__":
    main()

    