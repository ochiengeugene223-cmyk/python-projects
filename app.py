import json
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    try:
        with open("todos.json", "r") as f:
            todos = json.load(f)
    except FileNotFoundError:
        todos = []

    html = "<h1>My To-Do List</h1><ul>"
    for item in todos:
        mark = "✔" if item["done"] else "○"
        html += f"<li>{mark} {item['task']}</li>"
    html += "</ul>"
    return html
@app.route("/about")
def about():
    return "<h1>About me</h1><p>I am a web developer.</p>"
if __name__ == "__main__":
    app.run(debug=True)