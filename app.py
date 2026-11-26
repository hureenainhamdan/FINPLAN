
from flask import Flask, render_template, request, redirect, url_for, session
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "finplan-development-key")


def get_number(value):
    """Convert form input to a number safely."""
    try:
        number = float(value or 0)
        return max(number, 0)
    except ValueError:
        return 0


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/financial-info", methods=["GET", "POST"])
def financial_info():
    if request.method == "POST":
        income = get_number(request.form.get("income"))
        needs = get_number(request.form.get("needs"))
        wants = get_number(request.form.get("wants"))
        debt = get_number(request.form.get("debt"))
        current_savings = get_number(request.form.get("current_savings"))
        monthly_savings = get_number(request.form.get("monthly_savings"))

        if income <= 0:
            return render_template(
                "financial_info.html",
                error="Please enter a monthly income greater than RM0."
            )

        session["finance"] = {
            "income": income,
            "needs": needs,
            "wants": wants,
            "debt": debt,
            "current_savings": current_savings,
            "monthly_savings": monthly_savings
        }

        return redirect(url_for("concern"))

    return render_template("financial_info.html")


@app.route("/concern", methods=["GET", "POST"])
def concern():
    if "finance" not in session:
        return redirect(url_for("financial_info"))

    if request.method == "POST":
        selected_concern = request.form.get("concern")
        question = request.form.get("question", "").strip()

        allowed_concerns = ["purchase", "savings", "debt", "budget"]

        if selected_concern not in allowed_concerns:
            return render_template(
                "concern.html",
                error="Please select a financial concern."
            )

        session["assessment"] = {
            "concern": selected_concern,
            "question": question,
            "purchase_price": get_number(request.form.get("purchase_price")),
            "goal_amount": get_number(request.form.get("goal_amount")),
            "goal_duration": get_number(request.form.get("goal_duration")),
            "new_debt": get_number(request.form.get("new_debt"))
        }

        return redirect(url_for("result"))

    return render_template("concern.html")


@app.route("/result")
def result():
    if "finance" not in session or "assessment" not in session:
        return redirect(url_for("financial_info"))

    finance = session["finance"]
    assessment = session["assessment"]

    income = finance["income"]
    needs = finance["needs"]
    wants = finance["wants"]
    debt = finance["debt"]
    current_savings = finance["current_savings"]
    monthly_savings = finance["monthly_savings"]

    total_expenses = needs + wants
    remaining_balance = income - total_expenses - debt - monthly_savings

    savings_rate = (monthly_savings / income) * 100
    debt_ratio = (debt / income) * 100
    emergency_fund = (
        current_savings / total_expenses if total_expenses > 0 else 0
    )

    # Basic preliminary financial classifications
    savings_status = (
        "Good" if savings_rate >= 20
        else "Moderate" if savings_rate >= 10
        else "Low"
    )

    debt_status = (
        "Low" if debt_ratio <= 30
        else "Moderate" if debt_ratio <= 40
        else "High"
    )

    emergency_status = (
        "Strong" if emergency_fund > 6
        else "Sufficient" if emergency_fund >= 3
        else "Insufficient"
    )

    if remaining_balance < 0:
        budget_status = "Deficit"
    elif remaining_balance == 0:
        budget_status = "Balanced"
    else:
        budget_status = "Surplus"

    recommendation = ""
    explanation = ""
    next_steps = []

    concern_type = assessment["concern"]

    if concern_type == "purchase":
        price = assessment["purchase_price"]
        balance_after_purchase = remaining_balance - price

        if price <= 0:
            recommendation = "More Information Needed"
            explanation = "Enter the item's price to assess the purchase."
        elif balance_after_purchase < 0:
            recommendation = "Not Recommended Yet"
            explanation = (
                "The purchase price is higher than your current "
                "remaining monthly balance. Paying for it from this "
                "month's available balance would create a shortfall."
            )
        elif emergency_fund < 3:
            recommendation = "Consider Alternatives"
            explanation = (
                "Your current balance may cover the purchase, but "
                "your emergency fund is below the preliminary "
                "three-month reference level."
            )
        else:
            recommendation = "Potentially Affordable"
            explanation = (
                "Your remaining monthly balance can cover the stated "
                "price, and your emergency fund meets the preliminary "
                "three-month reference level. Consider other upcoming "
                "commitments before deciding."
            )

        next_steps = [
            "Compare prices and consider whether the item is necessary.",
            "Avoid using money allocated for essential commitments.",
            "Reassess your emergency savings after the purchase."
        ]

    elif concern_type == "savings":
        goal = assessment["goal_amount"]
        duration = assessment["goal_duration"]

        if goal <= 0 or duration <= 0:
            recommendation = "More Information Needed"
            explanation = "Enter a valid savings target and duration."
        else:
            required_monthly = max(
                (goal - current_savings) / duration, 0
            )

            if remaining_balance < required_monthly:
                recommendation = "Goal Needs Adjustment"
                explanation = (
                    f"You would need to save approximately "
                    f"RM{required_monthly:,.2f} monthly. This is higher "
                    f"than your current remaining balance."
                )
                next_steps = [
                    "Consider extending your savings duration.",
                    "Consider reducing your target amount.",
                    "Review non-essential monthly expenses."
                ]
            else:
                recommendation = "Goal Potentially Achievable"
                explanation = (
                    f"You would need to save approximately "
                    f"RM{required_monthly:,.2f} monthly. Your current "
                    f"remaining balance appears sufficient for this "
                    f"amount, based on the information provided."
                )
                next_steps = [
                    "Set aside the required amount consistently.",
                    "Review your progress every month.",
                    "Keep emergency savings separate from your goal."
                ]

    elif concern_type == "debt":
        new_debt = assessment["new_debt"]
        new_debt_ratio = (
            ((debt + new_debt) / income) * 100 if income > 0 else 0
        )

        if new_debt <= 0:
            recommendation = "More Information Needed"
            explanation = "Enter the proposed additional monthly repayment."
        elif remaining_balance - new_debt < 0:
            recommendation = "High Financial Pressure"
            explanation = (
                "Your remaining monthly balance would become negative "
                "after adding this repayment."
            )
        elif new_debt_ratio > 40:
            recommendation = "Consider Carefully"
            explanation = (
                "Your estimated debt-to-income ratio would exceed "
                "the preliminary 40% reference level."
            )
        else:
            recommendation = "Review Before Committing"
            explanation = (
                "The estimated repayment fits within your current "
                "remaining balance and the debt ratio is within the "
                "preliminary reference level. Check the full loan "
                "terms and other commitments before deciding."
            )

        next_steps = [
            "Review the total repayment amount and interest or profit rate.",
            "Check the repayment period and any additional charges.",
            "Avoid taking on repayments that leave too little flexibility."
        ]

    else:
        if remaining_balance < 0:
            recommendation = "Budget Needs Attention"
            explanation = (
                "Your monthly commitments and savings allocation exceed "
                "your stated income."
            )
        elif savings_rate < 10:
            recommendation = "Improve Savings Allocation"
            explanation = (
                "Your current savings rate is below the preliminary "
                "10% reference level."
            )
        elif wants > income * 0.30:
            recommendation = "Review Wants Spending"
            explanation = (
                "Your wants spending is above the preliminary "
                "30% budgeting reference."
            )
        else:
            recommendation = "Budget in a Positive Position"
            explanation = (
                "Your current budget has a non-negative remaining "
                "balance. Continue monitoring your spending and savings."
            )

        next_steps = [
            "Separate essential and non-essential expenses.",
            "Review spending regularly.",
            "Set a realistic monthly savings target."
        ]

    metrics = {
        "remaining_balance": remaining_balance,
        "savings_rate": savings_rate,
        "debt_ratio": debt_ratio,
        "emergency_fund": emergency_fund,
        "savings_status": savings_status,
        "debt_status": debt_status,
        "emergency_status": emergency_status,
        "budget_status": budget_status
    }

    session["result"] = {
        "recommendation": recommendation,
        "explanation": explanation,
        "next_steps": next_steps
    }

    return render_template(
        "result.html",
        finance=finance,
        assessment=assessment,
        metrics=metrics,
        recommendation=recommendation,
        explanation=explanation,
        next_steps=next_steps
    )


@app.route("/summary")
def summary():
    if "finance" not in session or "assessment" not in session:
        return redirect(url_for("financial_info"))

    return render_template(
        "summary.html",
        finance=session["finance"],
        assessment=session["assessment"],
        result=session.get("result", {})
    )


@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
