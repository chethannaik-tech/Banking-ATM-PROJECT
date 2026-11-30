
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from concurrent.futures import ThreadPoolExecutor
from threading import Lock, RLock
from decimal import Decimal, InvalidOperation

app = Flask(__name__)
app.secret_key = "banking-system-secret"

# Five bank accounts
accounts = {
    101: {"name": "Chethan Naik", "balance": Decimal("10000.00")},
    102: {"name": "Sachin", "balance": Decimal("5000.00")},
    103: {"name": "Rama", "balance": Decimal("8000.00")},
    104: {"name": "Arjun", "balance": Decimal("12000.00")},
    105: {"name": "Manoj", "balance": Decimal("15000.00")}
}

# Thread synchronization
account_locks = {
    number: RLock() for number in accounts
}

history_lock = Lock()
transaction_history = []

# Multithreading
executor = ThreadPoolExecutor(max_workers=10)


def add_history(message):
    with history_lock:
        transaction_history.insert(0, message)
        del transaction_history[100:]


def validate_amount(value):
    try:
        amount = Decimal(value).quantize(Decimal("0.01"))

        if not amount.is_finite() or amount <= 0:
            return None

        return amount

    except (InvalidOperation, TypeError, ValueError):
        return None


# Deposit operation
def deposit_operation(account_no, amount):
    with account_locks[account_no]:
        accounts[account_no]["balance"] += amount
        new_balance = accounts[account_no]["balance"]

    add_history(
        f"₹{amount:.2f} deposited into account {account_no}"
    )

    return True, f"Deposit successful. Balance: ₹{new_balance:.2f}"


# Withdrawal operation
def withdraw_operation(account_no, amount):
    with account_locks[account_no]:
        if accounts[account_no]["balance"] < amount:
            return False, "Insufficient balance."

        accounts[account_no]["balance"] -= amount
        new_balance = accounts[account_no]["balance"]

    add_history(
        f"₹{amount:.2f} withdrawn from account {account_no}"
    )

    return True, f"Withdrawal successful. Balance: ₹{new_balance:.2f}"


# Fund transfer operation
def transfer_operation(from_account, to_account, amount):

    if from_account == to_account:
        return False, "Choose two different accounts."

    first, second = sorted([from_account, to_account])

    with account_locks[first]:
        with account_locks[second]:

            if accounts[from_account]["balance"] < amount:
                return False, "Insufficient balance."

            accounts[from_account]["balance"] -= amount
            accounts[to_account]["balance"] += amount

    add_history(
        f"₹{amount:.2f} transferred from {from_account} to {to_account}"
    )

    return True, "Fund transfer successful."


# Balance enquiry operation
def balance_operation(account_no):
    with account_locks[account_no]:
        return accounts[account_no]["balance"]


# Dashboard
@app.route("/")
def index():

    with history_lock:
        history = list(transaction_history)

    return render_template(
        "index.html",
        accounts=accounts,
        history=history
    )


# Deposit route
@app.route("/deposit", methods=["POST"])
def deposit():

    account_no = request.form.get("account_no", type=int)
    amount = validate_amount(request.form.get("amount", ""))

    if account_no not in accounts:
        flash("Please select a valid account.", "error")

    elif amount is None:
        flash("Enter a valid amount.", "error")

    else:
        success, message = executor.submit(
            deposit_operation, account_no, amount
        ).result()

        flash(message, "success" if success else "error")

    return redirect(url_for("index"))


# Withdrawal route
@app.route("/withdraw", methods=["POST"])
def withdraw():

    account_no = request.form.get("account_no", type=int)
    amount = validate_amount(request.form.get("amount", ""))

    if account_no not in accounts:
        flash("Please select a valid account.", "error")

    elif amount is None:
        flash("Enter a valid amount.", "error")

    else:
        success, message = executor.submit(
            withdraw_operation, account_no, amount
        ).result()

        flash(message, "success" if success else "error")

    return redirect(url_for("index"))


# Transfer route
@app.route("/transfer", methods=["POST"])
def transfer():

    from_account = request.form.get("from_account", type=int)
    to_account = request.form.get("to_account", type=int)
    amount = validate_amount(request.form.get("amount", ""))

    if from_account not in accounts or to_account not in accounts:
        flash("Please select valid accounts.", "error")

    elif from_account == to_account:
        flash("Select two different accounts.", "error")

    elif amount is None:
        flash("Enter a valid amount.", "error")

    else:
        success, message = executor.submit(
            transfer_operation,
            from_account,
            to_account,
            amount
        ).result()

        flash(message, "success" if success else "error")

    return redirect(url_for("index"))


# Balance enquiry route
@app.route("/balance/<int:account_no>")
def balance(account_no):

    if account_no not in accounts:
        return jsonify({"error": "Account not found"}), 404

    current_balance = executor.submit(
        balance_operation, account_no
    ).result()

    return jsonify({
        "account_no": account_no,
        "name": accounts[account_no]["name"],
        "balance": f"{current_balance:.2f}"
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=14464,
        debug=True,
        threaded=True,
        use_reloader=False
    )
