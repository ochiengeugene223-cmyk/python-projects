import json
from flask import Flask, request, redirect

app = Flask(__name__)


@app.route("/add", methods=["POST"])
def add():
    task = request.form["task"].strip()
    if task:
        try:
            with open("todos.json", "r") as f:
                todos = json.load(f)
        except FileNotFoundError:
            todos = []
        todos.append({"task": task, "done": False})
        with open("todos.json", "w") as f:
            json.dump(todos, f, indent=2)
    return redirect("/")


@app.route("/")
def home():
    try:
        with open("todos.json", "r") as f:
            todos = json.load(f)
    except FileNotFoundError:
        todos = []
    html = "<style>body { font-family: Arial; background: #f0f4f8; margin: 40px; } h1 { color: #1a4d8f; } button { background: #1a4d8f; color: white; border: none; padding: 6px 14px; border-radius: 4px; } input { padding: 6px; } ul { list-style: none; padding: 0; max-width: 420px; } li { background: white; padding: 10px 14px; margin: 8px 0; border-radius: 6px; } a { color: #1a4d8f; margin-left: 8px; }</style>"
    html += "<h1>My To-Do List</h1>"
    html += '<form method="post" action="/add">'
    html += '<input name="task" placeholder="New task">'
    html += '<button>Add</button></form>'
    html += "<ul>"
    for i, item in enumerate(todos):
        mark = "✔" if item["done"] else "○"
        link = "" if item["done"] else f' <a href="/done/{i}">Done</a>'
        delete = f' <a href="/delete/{i}">Delete</a>'
        text = f'<s style="color: gray;">{item["task"]}</s>' if item["done"] else item["task"]
        html += f"<li>{mark} {text}{link}{delete}</li>"
    html += "</ul>"
    return html


@app.route("/done/<int:number>")
def done(number):
    with open("todos.json", "r") as f:
        todos = json.load(f)
    if 0 <= number < len(todos):
        todos[number]["done"] = True
        with open("todos.json", "w") as f:
            json.dump(todos, f, indent=2)
    return redirect("/")

@app.route("/delete/<int:number>")
def delete(number):
    with open("todos.json", "r") as f:
        todos = json.load(f)
    if 0 <= number < len(todos):
        todos.pop(number)
        with open("todos.json", "w") as f:
            json.dump(todos, f, indent=2)
    return redirect("/")

@app.route("/about")
def about():
    return "<h1>About me</h1><p>I am a web developer.</p>"


if __name__ == "__main__":
    app.run(debug=True)