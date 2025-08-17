from flask import Flask, render_template, request, redirect, url_for, jsonify
import json
import os

app = Flask(__name__)
DATA_FILE = "transactions.json"

# Load transactions
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"income": 0.0, "expenses": [], "savings": 0.0}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

# Save transactions
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Calculate savings
def calculate_savings(data):
    data["savings"] = data["income"] - sum(exp["amount"] for exp in data["expenses"])
    return data["savings"]


@app.route("/", methods=["GET", "POST"])
def dashboard():
    data = load_data()

    if request.method == "POST":
        if "add_income" in request.form:
            try:
                income = float(request.form.get("income"))
                data["income"] += income
            except:
                pass
        elif "add_expense" in request.form:
            try:
                desc = request.form.get("description")
                amount = float(request.form.get("amount"))
                category = request.form.get("category")
                if desc and category:
                    data["expenses"].append({"description": desc, "amount": amount, "category": category})
            except:
                pass
        calculate_savings(data)
        save_data(data)
        return redirect(url_for("dashboard"))

    return render_template("dashboard.html", data=data)

# API for chart.js
@app.route("/api/expenses")
def api_expenses():
    data = load_data()
    categories = {}
    for exp in data["expenses"]:
        categories[exp["category"]] = categories.get(exp["category"], 0) + exp["amount"]
    return jsonify(categories)

# Report by category
@app.route("/report", methods=["GET", "POST"])
def report():
    data = load_data()
    categories = set(exp["category"] for exp in data["expenses"])
    total = None
    selected = None
    if request.method == "POST":
        selected = request.form.get("category")
        total = sum(exp["amount"] for exp in data["expenses"] if exp["category"] == selected)
    return render_template("report.html", categories=categories, total=total, selected=selected)

if __name__ == "__main__":
    app.run(debug=True)
