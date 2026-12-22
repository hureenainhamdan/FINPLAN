"""Forward and backward chaining for FINPLAN."""

from knowledge_base import RULES, FACT_LABELS


def forward_chain(initial_facts):
    """Apply IF-THEN rules until no new facts can be inferred."""
    working_memory = set(initial_facts)
    fired_rules = []
    explanations = []
    changed = True

    while changed:
        changed = False
        for rule_id, conditions, conclusion, explanation in RULES:
            if conclusion not in working_memory and all(
                condition in working_memory for condition in conditions
            ):
                working_memory.add(conclusion)
                fired_rules.append(rule_id)
                explanations.append({
                    "id": rule_id,
                    "conditions": conditions,
                    "conclusion": conclusion,
                    "explanation": explanation,
                })
                changed = True

    return working_memory, fired_rules, explanations


def backward_chain_goal(goal_amount, duration_months, available_balance, current_savings):
    """Prove or disprove whether a savings goal is feasible.

    The hypothesis is GOAL_ACHIEVABLE. The required monthly saving is
    (goal amount - current savings) / duration, floored at zero.
    """
    if goal_amount <= 0 or duration_months <= 0:
        return {
            "goal": "More information needed",
            "achievable": None,
            "required_monthly": 0,
            "explanation": "A positive goal amount and duration are required.",
            "trace": ["Goal hypothesis cannot be evaluated because input is missing or invalid."],
        }

    required_monthly = max((goal_amount - current_savings) / duration_months, 0)
    trace = [
        "Hypothesis: the savings goal is achievable.",
        f"Sub-goal 1: calculate required monthly saving = RM{required_monthly:,.2f}.",
        f"Sub-goal 2: check available monthly balance = RM{available_balance:,.2f}.",
    ]

    if available_balance >= required_monthly:
        trace.append("Both sub-goals are satisfied; the goal is potentially achievable.")
        return {
            "goal": "Potentially achievable",
            "achievable": True,
            "required_monthly": required_monthly,
            "explanation": (
                "The available monthly balance is equal to or greater than "
                "the required monthly saving."
            ),
            "trace": trace,
        }

    trace.append("The available monthly balance is below the required monthly saving.")
    return {
        "goal": "Needs adjustment",
        "achievable": False,
        "required_monthly": required_monthly,
        "explanation": (
            "The required monthly saving is higher than the available monthly balance. "
            "Consider extending the duration or reducing the target."
        ),
        "trace": trace,
    }


def fact_details(facts):
    return [
        {"id": fact_id, "label": FACT_LABELS.get(fact_id, fact_id)}
        for fact_id in sorted(facts, key=lambda x: int(x[1:]) if x.startswith("F") and x[1:].isdigit() else 999)
    ]
