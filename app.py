from flask import Flask, render_template, request, redirect, url_for, session
import os

from calculations import calculate_financial_metrics
from inference_engine import forward_chain, backward_chain_goal, fact_details
from knowledge_base import FACT_LABELS, RULES, RULE_VALIDATION_NOTES

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "finplan-development-key")


def get_number(value):
    try:
        number = float(value or 0)
        return max(number, 0)
    except (ValueError, TypeError):
        return 0.0


def build_initial_facts(finance, assessment, metrics):
    facts = set()
    if metrics["income"] > 0:
        facts.add("F1")
    facts.update(["F2", "F3", "F4", "F6", "F7"])

    if metrics["debt"] > 0:
        facts.update(["F5", "F56"])
    else:
        facts.add("F57")

    focus_map = {"budget": "F8", "savings": "F9", "debt": "F10", "purchase": "F11"}
    if assessment.get("concern") in focus_map:
        facts.add(focus_map[assessment["concern"]])
    facts.add("F12" if assessment.get("question", "").strip() else "F13")

    balance = metrics["remaining_balance"]
    facts.add("F14" if balance > 0 else "F15" if balance == 0 else "F16")
    facts.add("F19" if balance < 0 else "F18" if balance == 0 else "F17" if metrics["savings_rate"] >= 20 else "F18")

    dti = metrics["debt_ratio"]
    facts.add("F20" if dti <= 30 else "F21" if dti <= 40 else "F22")
    facts.add("F29" if metrics["needs_ratio"] <= 50 else "F30")
    if metrics["wants_ratio"] > 30:
        facts.add("F31")

    rate = metrics["savings_rate"]
    facts.add("F32" if rate >= 20 else "F33" if rate >= 10 else "F34")

    ef = metrics["emergency_fund"]
    facts.add("F41" if ef < 3 else "F42" if ef <= 6 else "F43")

    concern = assessment.get("concern")
    proposed_cost = 0
    if concern == "purchase":
        proposed_cost = assessment.get("purchase_price", 0)
    elif concern == "savings":
        proposed_cost = max(assessment.get("goal_amount", 0) - metrics["current_savings"], 0)
    elif concern == "debt":
        proposed_cost = assessment.get("new_debt", 0)
    if proposed_cost > 0:
        facts.add("F47" if proposed_cost <= max(balance, 0) else "F48")
    return facts


def choose_recommendation(concern, working_memory, goal_result=None):
    if concern == "savings" and goal_result:
        if goal_result["achievable"] is True:
            return "Goal Potentially Achievable", goal_result["explanation"], [
                "Set aside the required amount consistently.",
                "Review your progress every month.",
                "Keep emergency savings separate from your goal.",
            ]
        if goal_result["achievable"] is False:
            return "Goal Needs Adjustment", goal_result["explanation"], [
                "Consider extending your savings duration.",
                "Consider reducing your target amount.",
                "Review non-essential monthly expenses.",
            ]

    if "F50" in working_memory:
        title, explanation = "Not Recommended Yet", "The inferred facts indicate that this decision may be unaffordable or financially risky."
    elif "F28" in working_memory:
        title, explanation = "Financial Situation Needs Attention", "The combination of budget, debt and emergency-fund facts indicates critical financial health."
    elif "F51" in working_memory:
        title, explanation = "Review Your Spending", "FINPLAN identified spending conditions that may need adjustment."
    elif "F52" in working_memory:
        title, explanation = "Review Your Debt Commitments", "FINPLAN identified debt-related conditions that deserve attention."
    elif "F54" in working_memory:
        title, explanation = "Build Your Emergency Fund", "Your emergency savings may not yet cover the recommended reference period."
    elif "F53" in working_memory:
        title, explanation = "Strengthen Your Savings", "Your current savings allocation could be improved."
    elif "F49" in working_memory:
        title, explanation = "Potentially Affordable", "The available facts support a positive assessment, subject to your other upcoming commitments."
    elif "F19" in working_memory:
        title, explanation = "Budget Needs Attention", "Your monthly commitments and savings allocation exceed your stated income."
    else:
        title, explanation = "Financial Assessment Completed", "FINPLAN has evaluated the available facts. Review the metrics and rule trace below."

    steps = [
        "Review your essential and non-essential expenses.",
        "Avoid committing money already allocated to essential needs.",
        "Set a realistic savings target and review it monthly.",
    ]
    if "F52" in working_memory:
        steps.insert(0, "Review repayment terms and consider seeking qualified debt advice.")
    if "F54" in working_memory:
        steps.insert(0, "Build an emergency fund gradually, based on your available balance.")
    return title, explanation, steps


def evaluate(finance, assessment):
    """Run the same calculation and rule pipeline for baseline and simulated inputs."""
    metrics = calculate_financial_metrics(finance)
    initial_facts = build_initial_facts(finance, assessment, metrics)
    working_memory, fired_rules, rule_explanations = forward_chain(initial_facts)
    goal_result = None
    if assessment.get("concern") == "savings":
        goal_result = backward_chain_goal(
            goal_amount=assessment.get("goal_amount", 0),
            duration_months=assessment.get("goal_duration", 0),
            available_balance=metrics["remaining_balance"],
            current_savings=metrics["current_savings"],
        )
    recommendation, explanation, next_steps = choose_recommendation(
        assessment.get("concern"), working_memory, goal_result
    )
    metrics.update({
        "savings_status": "Good" if metrics["savings_rate"] >= 20 else "Moderate" if metrics["savings_rate"] >= 10 else "Low",
        "debt_status": "Low" if metrics["debt_ratio"] <= 30 else "Moderate" if metrics["debt_ratio"] <= 40 else "High",
        "emergency_status": "Strong" if metrics["emergency_fund"] > 6 else "Sufficient" if metrics["emergency_fund"] >= 3 else "Insufficient",
        "budget_status": "Deficit" if metrics["remaining_balance"] < 0 else "Balanced" if metrics["remaining_balance"] == 0 else "Optimal" if metrics["savings_rate"] >= 20 else "Balanced",
    })
    return {
        "metrics": metrics,
        "initial_facts": fact_details(initial_facts),
        "facts": fact_details(working_memory),
        "fired_rules": fired_rules,
        "rule_explanations": rule_explanations,
        "goal_result": goal_result,
        "recommendation": recommendation,
        "explanation": explanation,
        "next_steps": next_steps,
        "knowledge_base_rule_count": len(RULES),
        "rule_validation_notes": RULE_VALIDATION_NOTES,
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/financial-info", methods=["GET", "POST"])
def financial_info():
    if request.method == "POST":
        finance = {key: get_number(request.form.get(key)) for key in [
            "income", "needs", "wants", "debt", "current_savings", "monthly_savings"
        ]}
        if finance["income"] <= 0:
            return render_template("financial_info.html", error="Please enter a monthly income greater than RM0.")
        session["finance"] = finance
        session.pop("assessment", None)
        session.pop("result", None)
        return redirect(url_for("concern"))
    return render_template("financial_info.html")


@app.route("/concern", methods=["GET", "POST"])
def concern():
    if "finance" not in session:
        return redirect(url_for("financial_info"))
    if request.method == "POST":
        selected = request.form.get("concern")
        if selected not in ["purchase", "savings", "debt", "budget"]:
            return render_template("concern.html", error="Please select a financial concern.")
        session["assessment"] = {
            "concern": selected,
            "question": request.form.get("question", "").strip(),
            "purchase_price": get_number(request.form.get("purchase_price")),
            "goal_amount": get_number(request.form.get("goal_amount")),
            "goal_duration": get_number(request.form.get("goal_duration")),
            "new_debt": get_number(request.form.get("new_debt")),
        }
        return redirect(url_for("result"))
    return render_template("concern.html")


@app.route("/result")
def result():
    if "finance" not in session or "assessment" not in session:
        return redirect(url_for("financial_info"))
    finance, assessment = session["finance"], session["assessment"]
    result_data = evaluate(finance, assessment)
    session["result"] = {key: result_data[key] for key in ["recommendation", "explanation", "next_steps"]}
    return render_template("result.html", finance=finance, assessment=assessment, **result_data)


@app.route("/simulate", methods=["GET", "POST"])
def simulate():
    if "finance" not in session or "assessment" not in session:
        return redirect(url_for("financial_info"))
    original_finance = session["finance"]
    assessment = session["assessment"]
    baseline = evaluate(original_finance, assessment)
    simulated_finance = dict(original_finance)
    if request.method == "POST":
        # Values are monthly RM changes, not stored transactions.
        simulated_finance["needs"] += get_number(request.form.get("extra_needs"))
        simulated_finance["wants"] += get_number(request.form.get("extra_wants"))
        simulated_finance["debt"] += get_number(request.form.get("extra_debt"))
        simulated_finance["monthly_savings"] += get_number(request.form.get("extra_savings"))
    simulated = evaluate(simulated_finance, assessment)
    changes = {
        "needs": simulated_finance["needs"] - original_finance["needs"],
        "wants": simulated_finance["wants"] - original_finance["wants"],
        "debt": simulated_finance["debt"] - original_finance["debt"],
        "monthly_savings": simulated_finance["monthly_savings"] - original_finance["monthly_savings"],
    }
    return render_template("simulator.html", baseline=baseline, simulated=simulated,
                           changes=changes, simulated_finance=simulated_finance)


@app.route("/summary")
def summary():
    if "finance" not in session or "assessment" not in session:
        return redirect(url_for("financial_info"))
    return render_template("summary.html", finance=session["finance"],
                           assessment=session["assessment"], result=session.get("result", {}))


@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
