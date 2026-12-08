
from flask import Flask, render_template, request, redirect, url_for
import budget

app = Flask(__name__)

@app.route("/")
def home():
    entries = budget.load_entries()

    income, expenses = budget.totals(entries)
    balance = income - expenses

    return render_template(
        "budget.html",
        income=income,
        expenses=expenses,
        balance=balance,
        entries=entries
    )
@app.route("/add", methods=["POST"])
def add_transaction():
    kind = request.form.get("type", "").strip().lower()
    category = request.form.get("category", "").strip()
    amount_text = request.form.get("amount", "").strip()

    if kind not in ("income", "expense") or not category:
        return redirect(url_for("home"))

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        return redirect(url_for("home"))

    entries = budget.load_entries()
    entries.append({
        "type": kind,
        "category": category,
        "amount": amount
    })

    budget.save_entries(entries)

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
