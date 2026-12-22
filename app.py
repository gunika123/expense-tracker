from flask import Flask, request, redirect
from markupsafe import escape
import sqlite3
app = Flask(__name__)

def run(query, values=()):
    con = sqlite3.connect("expenses.db")
    rows = con.execute(query, values).fetchall()
    con.commit()
    con.close()
    return rows

run("CREATE TABLE IF NOT EXISTS expenses (name TEXT, amount INTEGER)")
try:
        run("ALTER TABLE expenses ADD COLUMN category TEXT DEFAULT 'other'")
except sqlite3.OperationalError:
        pass

@app.route("/")

def home():
    page= """
    <meta charset="utf-8">
    <style>
        body { font-family: sans-serif; max-width: 500px; margin: 40px auto; background: #eef2ff; }
        h1 { color: #4f46e5; text-align: center; }
        h3 { text-align: right; }
        form { background: white; padding: 12px 16px; margin: 8px 0; border-radius: 10px; box-shadow: 0 2px 8px #0002; }
        input { padding: 8px; margin-right: 6px; border: 1px solid #ccc; border-radius: 6px; }
        button { background: #4f46e5; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; }
        button:hover { opacity: 0.8; }
        .del { background: #2c94e8; padding: 3px 8px; font-size: 12px; float: right; }
    </style>
    <h1>My Expense Tracker</h1>
    """
    total = 0
    for id, name, amount, category in run("SELECT rowid, name, amount, category FROM expenses"):
        page += f"""
        <form action="/delete/{id}" method="post">
            {escape(name)} ({escape(category)}): ₹{amount}
            <button class="del">Delete</button>
        </form>
        """
        total += amount
    page += f"<h3>Total Expenses: ₹{total}</h3>"
    page += """
    <form action="/add" method="post">
        <input name="name" placeholder="Expense" required>
        <input name="amount" type="number" placeholder="Amount" required>
        <select name="category">
            <option>Food</option>
            <option>Travel</option>
            <option>Shopping</option>
            <option>Other</option>
        </select>
        <button>Add</button>
    </form>
    """
    return page

@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    amount = int(request.form["amount"])
    category = request.form["category"]
    run("INSERT INTO expenses (name, amount, category) VALUES (?, ?, ?)",
        (name, amount, category))
    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    run("DELETE FROM expenses WHERE rowid = ?", (id,))
    return redirect("/")

app.run(debug=True)