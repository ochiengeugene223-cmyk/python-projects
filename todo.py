import json

FILE = "todos.json"

def load_todos():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_todos(todos):
    with open(FILE, "w") as f:
        json.dump(todos, f, indent=2)

def show_todos(todos):
    if not todos:
        print("Nothing to do!")
        return
    for i, item in enumerate(todos, start=1):
        mark = "x" if item["done"] else " "
        print(f"{i}. [{mark}] {item['task']}")

def add_todo(todos):
    task = input("New task: ").strip()
    if task:
        todos.append({"task": task, "done": False})
        save_todos(todos)

def complete_todo(todos):
    show_todos(todos)
    try:
        number = int(input("Which number is done? "))
        todos[number - 1]["done"] = True
        save_todos(todos)
    except (ValueError, IndexError):
        print("That's not a valid number.")

def delete_todo(todos):
    show_todos(todos)
    try:
        number = int(input("Which number to delete? "))
        removed = todos.pop(number - 1)
        save_todos(todos)
        print(f"Deleted: {removed['task']}")
    except (ValueError, IndexError):
        print("That's not a valid number.")

todos = load_todos()

while True:
    print("\n1. Show  2. Add  3. Complete  4. Delete  5. Quit")
    choice = input("Choose: ").strip()

    if choice == "1":
        show_todos(todos)
    elif choice == "2":
        add_todo(todos)
    elif choice == "3":
        complete_todo(todos)
    elif choice == "4":
        delete_todo(todos)
    elif choice == "5":
        break
    else:
        print("Please choose 1 to 5.")