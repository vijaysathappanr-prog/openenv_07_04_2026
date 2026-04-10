from my_env.score_utils import normalize_task_score


def _approx_match(actual, expected, tolerance=1.0):
    try:
        return abs(float(actual) - float(expected)) <= tolerance
    except Exception:
        return False


def grade_state(state, task):
    score = 0.0

    goal_text = (state.goal or "").lower()
    plan_text = " ".join(state.draft_plan).lower()
    tools_text = " ".join(state.tools).lower()
    timeline_text = (state.timeline or "").lower()
    finance_text = " ".join(str(item).lower() for item in state.financial_topics)
    combined = " ".join([goal_text, plan_text, tools_text, timeline_text, finance_text])
    expected_financials = task.get("expected_financials", {})

    if state.goal and len(state.goal.strip()) > 5:
        score += 0.15

    if len(state.draft_plan) >= 3:
        score += 0.2

    hits = 0
    for kw in task["expected_keywords"]:
        if kw.lower() in combined:
            hits += 1
    score += min(hits / len(task["expected_keywords"]), 1.0) * 0.2

    financial_hits = 0
    if expected_financials:
        if _approx_match(state.monthly_salary, expected_financials.get("salary", 0)):
            financial_hits += 1
        if _approx_match(state.monthly_expenses, expected_financials.get("expenses", 0)):
            financial_hits += 1
        if _approx_match(state.target_amount, expected_financials.get("target_amount", 0)):
            financial_hits += 1
        if _approx_match(state.monthly_surplus, expected_financials.get("monthly_surplus", 0)):
            financial_hits += 1
    score += min(financial_hits / 4.0, 1.0) * 0.2

    if state.monthly_goal_savings > 0 and state.monthly_investment_amount >= 0:
        score += 0.05

    if state.estimated_months > 0:
        score += 0.05

    if state.timeline.strip():
        score += 0.1

    if state.done:
        score += 0.1

    return normalize_task_score(score)
