"""Forward and backward chaining for FINPLAN."""
from knowledge_base import RULES, FACT_LABELS


def forward_chain(initial_facts):
    """Apply every satisfied production rule once until working memory stabilizes.

    A rule is recorded as fired even when its conclusion is already known. This
    preserves the full reasoning trace when several rules support one fact.
    """
    working_memory = set(initial_facts)
    fired_rules = []
    explanations = []
    fired_ids = set()
    changed = True

    while changed:
        changed = False
        for rule_id, conditions, conclusion, explanation in RULES:
            if rule_id in fired_ids:
                continue
            if all(condition in working_memory for condition in conditions):
                fired_ids.add(rule_id)
                fired_rules.append(rule_id)
                explanations.append({
                    "id": rule_id,
                    "conditions": conditions,
                    "conclusion": conclusion,
                    "explanation": explanation,
                })
                if conclusion not in working_memory:
                    working_memory.add(conclusion)
                    changed = True
    return working_memory, fired_rules, explanations


def backward_chain_goal(goal_amount, duration_months, available_balance, current_savings):
    """Backward-chain the GOAL_ACHIEVABLE hypothesis using required monthly saving."""
    if goal_amount <= 0 or duration_months <= 0:
        return {"goal": "More information needed", "achievable": None,
                "required_monthly": 0,
                "explanation": "A positive goal amount and duration are required.",
                "trace": ["Goal hypothesis cannot be evaluated because input is missing or invalid."]}
    required_monthly = max((goal_amount - current_savings) / duration_months, 0)
    trace = ["Hypothesis: the savings goal is achievable.",
             f"Sub-goal 1: calculate required monthly saving = RM{required_monthly:,.2f}.",
             f"Sub-goal 2: check available monthly balance = RM{available_balance:,.2f}."]
    achievable = available_balance >= required_monthly
    trace.append("Both sub-goals are satisfied; the goal is potentially achievable." if achievable
                 else "The available monthly balance is below the required monthly saving.")
    return {"goal": "Potentially achievable" if achievable else "Needs adjustment",
            "achievable": achievable, "required_monthly": required_monthly,
            "explanation": ("The available monthly balance is equal to or greater than the required monthly saving."
                            if achievable else "The required monthly saving is higher than the available monthly balance. Consider extending the duration or reducing the target."),
            "trace": trace}


def fact_details(facts):
    return [{"id": fact_id, "label": FACT_LABELS.get(fact_id, fact_id)}
            for fact_id in sorted(facts, key=lambda x: int(x[1:]) if x.startswith("F") and x[1:].isdigit() else 999)]
