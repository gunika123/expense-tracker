from flask import Flask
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

    return page

app.run(debug=True)