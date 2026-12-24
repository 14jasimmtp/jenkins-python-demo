from flask import Flask, render_template_string, request, redirect
import requests
import os

app = Flask(__name__)

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://backend:5000"
)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Docker Task Manager</title>
</head>
<body>
    <h1>Docker Task Manager</h1>

    <form method="POST" action="/add">
        <input name="title" placeholder="Enter a task" required>
        <button type="submit">Add Task</button>
    </form>

    <h2>Tasks</h2>

    <ul>
    {% for task in tasks %}
        <li>{{ task.title }}</li>
    {% endfor %}
    </ul>
</body>
</html>
"""


@app.route("/")
def home():
    response = requests.get(
        f"{BACKEND_URL}/tasks",
        timeout=5
    )

    tasks = response.json()

    return render_template_string(
        HTML,
        tasks=tasks
    )


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()

    if title:
        requests.post(
            f"{BACKEND_URL}/tasks",
            json={"title": title},
            timeout=5
        )

    return redirect("/")


@app.route("/health")
def health():
    return "Frontend healthy"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)