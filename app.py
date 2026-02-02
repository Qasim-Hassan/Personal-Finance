from flask import Flask, render_template, request, jsonify
import csv
import os

app = Flask(__name__)

FILE = "transactions.csv"
FIELDS = ["TYPE", "CATEGORY", "AMOUNT"]

VALID_TYPES = {"income", "expense"}
VALID_CATEGORIES = {"food", "rent", "salary", "entertainment"}


def ensure_file():
    if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
        with open(FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()


# ---- Pages ----
@app.route("/")
def home():
    return render_template("add.html")


@app.route("/add")
def add_page():
    return render_template("add.html")


@app.route("/transactions")
def transactions_page():
    return render_template("transactions.html")


@app.route("/report")
def report_page():
    return render_template("report.html")


# ---- API (note the /api prefix) ----
@app.route("/api/transactions", methods=["GET"])
def api_get_transactions():
    ensure_file()
    out = []
    with open(FILE, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            out.append({
                "type": r["TYPE"],
                "category": r["CATEGORY"],
                "amount": int(r["AMOUNT"])
            })
    return jsonify(out)


@app.route("/api/transactions", methods=["POST"])
def api_add_transaction():
    data = request.get_json() or {}
    txn_type = (data.get("type") or "").lower()
    category = (data.get("category") or "").lower()
    amount = data.get("amount")

    if txn_type not in VALID_TYPES:
        return jsonify({"error": "Invalid type"}), 400

    try:
        amount = int(amount)
        if amount <= 0:
            raise ValueError()
    except Exception:
        return jsonify({"error": "Amount must be positive"}), 400

    ensure_file()
    with open(FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow({"TYPE": txn_type, "CATEGORY": category, "AMOUNT": amount})

    return jsonify({"status": "ok"})


@app.route("/report-data")
def report_data():
    ensure_file()
    total_income, total_expense = 0, 0
    with open(FILE, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            amt = int(r["AMOUNT"])
            if r["TYPE"] == "income":
                total_income += amt
            else:
                total_expense += amt
    return jsonify({
        "total_income": total_income,
        "total_expense": total_expense,
        "net": total_income - total_expense
    })


if __name__ == "__main__":
    app.run(debug=True)
