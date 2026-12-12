from openpyxl import Workbook
from openpyxl.styles import Font
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
import budget
from datetime import datetime, date
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = "budget-tracker-secret-key"


# HOME PAGE

@app.route("/")
def home():
    entries = budget.load_entries()

    # Calculate spending by category
    category_totals = {}

    for entry in entries:
        if entry.get("type") == "expense":
            category = entry.get("category", "Other")
            amount = float(entry.get("amount", 0))

            category_totals[category] = category_totals.get(category, 0) + amount

    # Find highest spending category
    highest_category = max(
        category_totals,
        key=category_totals.get
    ) if category_totals else "No expenses yet"

    highest_amount = category_totals.get(highest_category, 0)

    # Calculate average monthly expenses
    monthly_expenses = {}

    for entry in entries:
        if entry.get("type") == "expense":
            transaction_date = entry.get("date", "")
            month = transaction_date[:7]

            if len(month) == 7:
                amount = float(entry.get("amount", 0))
                monthly_expenses[month] = monthly_expenses.get(month, 0) + amount

    average_monthly_expenses = (
        sum(monthly_expenses.values()) / len(monthly_expenses)
        if monthly_expenses else 0
    )

    # Pagination
    per_page = 10
    page = request.args.get("page", 1, type=int)

    total_pages = (len(entries) + per_page - 1) // per_page
    total_pages = max(1, total_pages)

    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    end = start + per_page

    paginated_entries = entries[start:end]

    # Calculate dashboard totals
    income, expenses = budget.totals(entries)
    balance = income - expenses

    # Calculate current month expenses
    current_month = datetime.now().strftime("%Y-%m")

    this_month_expenses = sum(
        float(entry.get("amount", 0))
        for entry in entries
        if entry.get("type") == "expense"
        and entry.get("date", "").startswith(current_month)
    )

    # Calculate budget progress
    monthly_limit = budget.load_monthly_limit()

    budget_percentage = (
        (this_month_expenses / monthly_limit) * 100
        if monthly_limit > 0 else 0
    )

    remaining_budget = monthly_limit - this_month_expenses
    budget_progress_width = min(budget_percentage, 100)

    return render_template(
        "budget.html",
        income=income,
        expenses=expenses,
        balance=balance,
        entries=paginated_entries,
        total_pages=total_pages,
        current_page=page,
        highest_category=highest_category,
        highest_amount=highest_amount,
        average_monthly_expenses=average_monthly_expenses,
        this_month_expenses=this_month_expenses,
        monthly_limit=monthly_limit,
        budget_percentage=budget_percentage,
        remaining_budget=remaining_budget,
        budget_progress_width=budget_progress_width
    )
# MONTHLY FINANCIAL REPORT
@app.route("/monthly-report")
def monthly_report():
    entries = budget.load_entries()

    selected_month = request.args.get(
        "month",
        datetime.now().strftime("%Y-%m")
    )

    monthly_entries = [
        entry for entry in entries
        if entry.get("date", "").startswith(selected_month)
    ]

    income = sum(
        entry["amount"] for entry in monthly_entries
        if entry["type"] == "income"
    )

    expenses = sum(
        entry["amount"] for entry in monthly_entries
        if entry["type"] == "expense"
    )

    savings = income - expenses
    plt.figure(figsize=(6, 4))

    plt.bar(
        ["Income", "Expenses"],
        [income, expenses],
        color=["green", "red"]
    )

    plt.title("Monthly Income vs Expenses")
    plt.ylabel("Amount (KSh)")

    plt.savefig("static/monthly_chart.png")
    plt.close()

    return render_template(
        "monthly_report.html",
        income=income,
        expenses=expenses,
        savings=savings,
        selected_month=selected_month
    )
# DOWNLOAD MONTHLY REPORT AS PDF


@app.route("/download-monthly-report")
def download_monthly_report():
    entries = budget.load_entries()

    selected_month = request.args.get(
        "month",
        datetime.now().strftime("%Y-%m")
    )

    monthly_entries = [
        entry for entry in entries
        if entry.get("date", "").startswith(selected_month)
    ]

    income = sum(
        entry["amount"] for entry in monthly_entries
        if entry["type"] == "income"
    )

    expenses = sum(
        entry["amount"] for entry in monthly_entries
        if entry["type"] == "expense"
    )

    savings = income - expenses

    buffer = BytesIO()

    pdf = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    content = []

    content.append(Paragraph("Monthly Financial Report", styles["Title"]))
    content.append(Spacer(1, 20))

    content.append(Paragraph(f"Month: {selected_month}", styles["Normal"]))
    content.append(Spacer(1, 15))

    content.append(Paragraph(f"Total Income: KSh {income:,.2f}", styles["Normal"]))
    content.append(Paragraph(f"Total Expenses: KSh {expenses:,.2f}", styles["Normal"]))
    content.append(Paragraph(f"Monthly Savings: KSh {savings:,.2f}", styles["Normal"]))

    pdf.build(content)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"monthly_report_{selected_month}.pdf",
        mimetype="application/pdf"
    )
# EXPORT TRANSACTIONS TO EXCEL
@app.route("/export-excel")
def export_excel():
    entries = budget.load_entries()

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Transactions"

    sheet.append(["Type", "Category", "Date", "Amount (KSh)"])

    for entry in entries:
        sheet.append([
            entry.get("type", ""),
            entry.get("category", ""),
            entry.get("date", ""),
            entry.get("amount", 0)
        ])

    for cell in sheet[1]:
        cell.font = Font(bold=True)

    sheet.column_dimensions["A"].width = 15
    sheet.column_dimensions["B"].width = 20
    sheet.column_dimensions["C"].width = 15
    sheet.column_dimensions["D"].width = 20

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="budget_transactions.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ADD TRANSACTION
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
    "amount": amount,
    "date": datetime.now().strftime("%Y-%m-%d")
})

    budget.save_entries(entries)

    flash("Transaction added successfully!")
    return redirect(url_for("home"))


# DELETE TRANSACTION
@app.route("/delete/<int:index>", methods=["POST"])
def delete_transaction(index):
    entries = budget.load_entries()

    if 0 <= index < len(entries):
        entries.pop(index)
        budget.save_entries(entries)

    return redirect(url_for("home"))
# EDIT TRANSACTION
@app.route("/edit/<int:index>", methods=["GET", "POST"])
def edit_transaction(index):
    entries = budget.load_entries()

    if index < 0 or index >= len(entries):
        return redirect(url_for("home"))

    entry = entries[index]

    if request.method == "POST":
        entry["type"] = request.form.get("type", "").strip().lower()
        entry["category"] = request.form.get("category", "").strip()
        entry["amount"] = float(request.form.get("amount", 0))

        budget.save_entries(entries)
        flash("Transaction updated successfully!")
        return redirect(url_for("home"))

    return render_template("edit.html", entry=entry, index=index)

# BAR CHART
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

    return send_file(
        "static/spending_chart.png",
        mimetype="image/png"
    )


@app.route("/pie-chart")
def pie_chart():
    entries = budget.load_entries()
    totals = budget.category_totals(entries)

    if not totals:
        return "No expenses available to display yet."

    fig, ax = plt.subplots(figsize=(9, 5))

    wedges, texts, autotexts = ax.pie(
        totals.values(),
        autopct="%1.1f%%",
        startangle=90
    )

    ax.legend(
        wedges,
        totals.keys(),
        title="Categories",
        loc="center left",
        bbox_to_anchor=(1, 0.5)
    )

    ax.set_title("Spending Distribution by Category")
    ax.set_aspect("equal")

    fig.tight_layout(rect=[0, 0, 0.78, 1])

    fig.savefig("static/pie_chart.png")
    plt.close(fig)

    return send_file(
        "static/pie_chart.png",
        mimetype="image/png"
    )


@app.route("/update-monthly-limit", methods=["POST"])
def update_monthly_limit():
    amount = request.form.get("monthly_limit", type=float)

    if amount is None or amount <= 0:
        flash("Please enter a valid monthly spending limit.")
        return redirect(url_for("home"))

    budget.save_monthly_limit(amount)

    flash("Monthly spending limit updated successfully!")

    return redirect(url_for("home"))
if __name__ == "__main__":
    app.run(debug=True)
