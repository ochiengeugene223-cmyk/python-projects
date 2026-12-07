import json

FILE = "budget.json"
def add_entry(entries):
    kind = input("income or expense? ").strip().lower()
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
        json.dump(entries, f, indent=2)


entries = load_entries()
add_entry(entries)
print("Entries so far:", len(entries))