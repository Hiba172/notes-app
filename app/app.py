import os

import psycopg2
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Student Notes</title>
<h1>Student Notes</h1>
<form method="post" action="/add">
  <input id="note" name="note" required>
  <button id="add">Add</button>
</form>
<ul id="notes">
{% for note in notes %}
  <li>
    <span>{{ note[1] }}</span>
    <form method="post" action="/delete/{{ note[0] }}">
      <button>Delete</button>
    </form>
  </li>
{% endfor %}
</ul>
"""


def run_sql(sql, params=(), fetch=False):
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()


@app.get("/")
def index():
    notes = run_sql("SELECT id, text FROM notes ORDER BY id", fetch=True)
    return render_template_string(PAGE, notes=notes)


@app.post("/add")
def add():
    run_sql("INSERT INTO notes (text) VALUES (%s)", (request.form["note"],))
    return redirect("/")


@app.post("/delete/<int:note_id>")
def delete(note_id):
    run_sql("DELETE FROM notes WHERE id = %s", (note_id,))
    return redirect("/")


@app.get("/health")
def health():
    run_sql("SELECT 1", fetch=True)
    return "OK"


if __name__ == "__main__":
    run_sql("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, text TEXT)")
    app.run(host="0.0.0.0", port=5000)
