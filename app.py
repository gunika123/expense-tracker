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

@app.route("/")
def home():
    page = "<h1>My Expense Tracker</h1>"
    total = 0
    for id, name, amount in run("SELECT rowid, name, amount FROM expenses"):
        page += f"""
        <form action="/delete/{id}" method="post">
            {escape(name)}: ₹{amount}
            <button>Delete</button>
        </form>
        """
        total += amount
    page += f"<h3>Total Expenses: ₹{total}</h3>"
    page += """
    <form action="/add" method="post">
        <input name="name" placeholder="Expense" required>
        <input name="amount" type="number" placeholder="Amount" required>
        <button>Add</button>
    </form>
    """
    return page

@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    amount = int(request.form["amount"])
    run("INSERT INTO expenses VALUES (?, ?)", (name, amount))
    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    run("DELETE FROM expenses WHERE rowid = ?", (id,))
    return redirect("/")

app.run(debug=True)