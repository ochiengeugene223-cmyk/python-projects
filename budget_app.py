from flask import Flask, render_template, request, redirect, url_for, send_file, flash
import budget
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt 

app = Flask(__name__)
app.secret_key = "budget-tracker-secret-key"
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

    if kind not in ("income", "expense"):
        flash("Please select a valid transaction type.")
        return redirect(url_for("home"))

    if not category:
        flash("Please enter a category.")
        return redirect(url_for("home"))

    try:
        amount = float(amount_text)

        if amount <= 0:
            flash("Amount must be greater than zero.")
            return redirect(url_for("home"))

    except ValueError:
        flash("Please enter a valid amount.")
        return redirect(url_for("home"))

    entries = budget.load_entries()

    entries.append({
        "type": kind,
        "category": category,
        "amount": amount
    })

    budget.save_entries(entries)

    flash("Transaction added successfully!")
    return redirect(url_for("home"))

@app.route("/delete/<int:index>", methods=["POST"])
def delete_transaction(index):
    entries = budget.load_entries()

    if 0 <= index < len(entries):
        entries.pop(index)
        budget.save_entries(entries)

    return redirect(url_for("home"))
@app.route("/chart")
def spending_chart():
    entries = budget.load_entries()
    totals = budget.category_totals(entries)

    if not totals:
        return "No expenses available to display yet."

    plt.figure(figsize=(7, 5))
    plt.bar(totals.keys(), totals.values())

    plt.title("Spending by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount (KSh)")

    plt.tight_layout()
    plt.savefig("static/spending_chart.png")
    plt.close()

    return send_file("static/spending_chart.png", mimetype="image/png")


if __name__ == "__main__":
    app.run(debug=True)
