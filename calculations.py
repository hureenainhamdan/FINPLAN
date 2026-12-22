"""Financial calculations used by FINPLAN.

All amounts are monthly RM values unless stated otherwise.
"""

def calculate_financial_metrics(finance):
    income = float(finance.get("income", 0) or 0)
    needs = float(finance.get("needs", 0) or 0)
    wants = float(finance.get("wants", 0) or 0)
    debt = float(finance.get("debt", 0) or 0)
    current_savings = float(finance.get("current_savings", 0) or 0)
    monthly_savings = float(finance.get("monthly_savings", 0) or 0)

    total_expenses = needs + wants
    remaining_balance = income - total_expenses - debt - monthly_savings

    def ratio(value):
        return (value / income * 100) if income > 0 else 0.0

    savings_rate = ratio(monthly_savings)
    debt_ratio = ratio(debt)
    needs_ratio = ratio(needs)
    wants_ratio = ratio(wants)

    # Emergency fund coverage is based on essential + non-essential monthly expenses.
    emergency_fund_months = (
        current_savings / total_expenses if total_expenses > 0 else 0.0
    )

    return {
        "income": income,
        "needs": needs,
        "wants": wants,
        "debt": debt,
        "current_savings": current_savings,
        "monthly_savings": monthly_savings,
        "total_expenses": total_expenses,
        "remaining_balance": remaining_balance,
        "savings_rate": savings_rate,
        "debt_ratio": debt_ratio,
        "needs_ratio": needs_ratio,
        "wants_ratio": wants_ratio,
        "emergency_fund": emergency_fund_months,
    }
