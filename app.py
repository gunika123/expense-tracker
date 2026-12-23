from flask import Flask, request, redirect, session
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash
import os
import sqlite3
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-test-key")
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")

def run(query, values=()):
    con = sqlite3.connect(DB)
    rows = con.execute(query, values).fetchall()
    con.commit()
    con.close()
    return rows

run("CREATE TABLE IF NOT EXISTS users (username TEXT UNIQUE, password TEXT)")
run("CREATE TABLE IF NOT EXISTS expenses (name TEXT, amount INTEGER)")
for column in ["category TEXT DEFAULT 'Other'", "user_id INTEGER"]:
    try:
        run(f"ALTER TABLE expenses ADD COLUMN {column}")
    except sqlite3.OperationalError:
        pass

STYLE = """
<meta charset="utf-8">
<style>
    body { font-family: sans-serif; max-width: 500px; margin: 40px auto; background: #eef2ff; }
    h1 { color: #4f46e5; text-align: center; }
    h3 { text-align: right; }
    form { background: white; padding: 12px 16px; margin: 8px 0; border-radius: 10px; box-shadow: 0 2px 8px #0002; }
    input { padding: 8px; margin: 4px; border: 1px solid #ccc; border-radius: 6px; }
    select { appearance: none; background: #eef2ff; color: #4f46e5; font-weight: bold; border: 1px solid #4f46e5; border-radius: 20px; padding: 8px 18px; margin: 4px; cursor: pointer; }
    select:hover { background: #e0e7ff; }
    button { background: #4f46e5; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; }
    button:hover { opacity: 0.8; }
    .del { float: right; background: white; color: #ef4444; border: 1px solid #ef4444; border-radius: 20px; padding: 3px 12px; font-size: 12px; }
</style>
"""

@app.route("/")
def home():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session["user_id"]
    username = session["username"]
    page = STYLE +f"<h1>Welcome,{escape(username)}</h1>"
    page +=  "<h1>My Expense Tracker</h1><a href='/logout'>Logout</a>"

    total = 0
    query = "SELECT rowid, name, amount, category FROM expenses WHERE user_id = ?"
    for id, name, amount, category in run(query, (user_id,)):
        page += f"""
        <form action="/delete/{id}" method="post">
            {escape(name)} ({escape(category)}): ₹{amount}
            <button class="del">Delete</button>
        </form>
        """
        total += amount
    page += f"<h3>Total Expenses: ₹{total}</h3>"

    query = "SELECT category, SUM(amount) FROM expenses WHERE user_id = ? GROUP BY category"
    for category, amount in run(query, (user_id,)):
        percent = amount * 100 / total if total else 0
        page += f"""
        <p>{escape(category)}: ₹{amount}</p>
        <div style="background:#4f46e5; height:12px; border-radius:6px; width:{percent}%"></div>
        """

    page += """
    <form action="/add" method="post">
        <input name="name" placeholder="Expense" required>
        <input name="amount" type="number" placeholder="Amount" required>
        <select name="category">
            <option value="Food">🍔 Food ▾</option>
            <option value="Travel">🚌 Travel ▾</option>
            <option value="Shopping">🛍️ Shopping ▾</option>
            <option value="Other">📦 Other ▾</option>
        </select>
        <button>Add</button>
    </form>
    """
    return page

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = run("SELECT rowid, password FROM users WHERE username = ?", (username,))
        if request.form["action"] == "signup":
            if user:
                message = "Username pehle se hai"
            else:
                run("INSERT INTO users VALUES (?, ?)",
                    (username, generate_password_hash(password)))
                message = "Account ban gaya, ab login karo"
        elif user and check_password_hash(user[0][1], password):
            session["user_id"] = user[0][0]
            session["username"] = username
            return redirect("/")
        else:
            message = "Galat username ya password"
    return STYLE + f"""
    <h1>Login</h1>
    <p>{message}</p>
    <form method="post">
        <input name="username" placeholder="Username" required>
        <input name="password" type="password" placeholder="Password" required>
        <button name="action" value="login">Login</button>
        <button name="action" value="signup">Sign up</button>
    </form>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/add", methods=["POST"])
def add():
    if "user_id" not in session:
        return redirect("/login")
    run("INSERT INTO expenses (name, amount, category, user_id) VALUES (?, ?, ?, ?)",
        (request.form["name"], int(request.form["amount"]),
         request.form["category"], session["user_id"]))
    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if "user_id" not in session:
        return redirect("/login")
    run("DELETE FROM expenses WHERE rowid = ? AND user_id = ?", (id, session["user_id"]))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)