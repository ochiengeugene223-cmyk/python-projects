import json
import matplotlib.pyplot as plt
from matplotlib.pyplot import show

import os

FILE = os.path.join(os.path.dirname(__file__), "budget.json")
def add_entry(entries):
    kind = input("income or expense? ").strip().lower()
    if kind not in ("income", "expense"):
        print("Type must be income or expense.")
        return
    category = input("Category (e.g. food, rent, salary): ").strip().lower()
    amount = float(input("Amount: "))
    entries.append({"type": kind, "category": category, "amount": amount})
    save_entries(entries)
    print("Saved!")

def load_entries():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
def save_entries(entries):
    with open(FILE, "w") as f:
        json.dump(entries, f, indent=4)

def totals(entries):
    income = 0
    expenses = 0
    for e in entries:
        if e["type"] == "income":
            income = income + e["amount"]
        else:
            expenses = expenses + e["amount"]
    return income, expenses

def show_balance(entries):
    income, expenses = totals(entries)
    print("Income:", income)
    print("Expenses:", expenses)
    print("Balance:", income - expenses)
    for e in entries:
        print(f"- {e['type']} | {e['category']} | {e['amount']}")
def category_totals(entries):
    totals = {}
    for e in entries:
       if e["type"] == "expense":
            name = e["category"]
            totals[name] = totals.get(name, 0) + e["amount"]
    return totals
def chart_categories(entries):
    totals = category_totals(entries)
    if not totals:
        print("No expenses yet.")
        return
    plt.figure(figsize=(7, 5))
    plt.bar(list(totals.keys()), list(totals.values()), color="#1a4d8f")
    plt.title("Spending by Category")
    plt.ylabel("Amount")
    plt.tight_layout()
    plt.show()
def list_entries(entries):
    if not entries:
        print("No entries yet.")
        return
    for i, e in enumerate(entries, start=1):
        print(f"{i}. {e['type']} | {e['category']} | {e['amount']}")
def delete_entry(entries):
    list_entries(entries)
    if not entries:
        return
    try:
        number = int(input("Which number to delete? "))
        removed = entries.pop(number - 1)
        save_entries(entries)
        print(f"Deleted: {removed['category']} {removed['amount']}")
    except (ValueError, IndexError):
        print("That's not a valid number.")
entries = load_entries()
def show_categories(entries):
    totals = category_totals(entries)
    if not totals:
        print("No expenses yet.")
        return
    for name, total in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        print(f"{name}: {total}")

if __name__ == "__main__":
    entries = load_entries()

    while True:
        print("\n1. Add  2. Balance  3. Categories  4. Chart  5. Delete  6. Quit")
        choice = input("Choose: ").strip()

        if choice == "1":
            add_entry(entries)
        elif choice == "2":
            show_balance(entries)
        elif choice == "3":
            show_categories(entries)
        elif choice == "4":
            chart_categories(entries)
        elif choice == "5":
            delete_entry(entries)
        elif choice == "6":
            break
        else:
            print("Please choose 1 to 6.")

MONTHLY_LIMIT = 10000
def load_monthly_limit():
    try:
        with open("settings.json", "r") as file:
            settings = json.load(file)

        return float(settings.get("monthly_limit", 10000))

    except (FileNotFoundError, json.JSONDecodeError):
        return 10000


def save_monthly_limit(amount):
    settings = {
        "monthly_limit": amount
    }

    with open("settings.json", "w") as file:
        json.dump(settings, file, indent=4)