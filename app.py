from flask import Flask,request,redirect
app = Flask(__name__)
expenses = [{"name": "chai", "amount": 20},
            {"name":"coffee:", "amount": 30},
            {"name":"milk", "amount": 40}]
@app.route("/")
def home():
    page ="<h1>My Expense Tracker</h1>"
    for e in expenses:
        page+=f"<li>{e['name']}:{e['amount']}</li>"
        page+="</ul>"
        total =0
        for e in expenses:
            total+=e['amount']
        page+=f"<h3>Total Expenses:{total}</h3>"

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
    expenses.append({"name": name, "amount": amount})
    return redirect("/")
app.run(debug=True)