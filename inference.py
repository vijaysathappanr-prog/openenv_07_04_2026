import json
import math
import re
import sys

import requests
from requests import RequestException

from config import API_KEY, ENV_SERVER_URL, MODEL_NAME
from my_env.env import FinanceManagementEnv
from openai_client import get_openai_client

TASKS = ["easy", "medium", "hard"]
LOCAL_ENV = FinanceManagementEnv()
USE_LOCAL_ENV = False
MIN_TASK_SCORE = 0.001
MAX_TASK_SCORE = 0.999


def log_start(task):
    print(f"[START] task={task} env=finance_management_env model={MODEL_NAME}", flush=True)


def log_step(step, action, reward, done, error):
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error={error or 'null'}",
        flush=True,
    )


def log_end(success, steps, score, rewards):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}",
        flush=True,
    )


def log_mode(mode):
    print(f"[DEBUG] backend={mode}", file=sys.stderr, flush=True)


def normalize_task_score_for_output(score):
    try:
        score = float(score)
    except Exception:
        return MIN_TASK_SCORE

    if score != score:
        return MIN_TASK_SCORE
    if score <= 0.0:
        return MIN_TASK_SCORE
    if score >= 1.0:
        return MAX_TASK_SCORE

    rounded = round(score, 3)
    if rounded <= 0.0:
        return MIN_TASK_SCORE
    if rounded >= 1.0:
        return MAX_TASK_SCORE
    return rounded


def local_post(path, payload):
    if path == "/reset":
        return LOCAL_ENV.reset(payload.get("task_name", "easy")).model_dump()
    if path == "/step":
        return LOCAL_ENV.step(payload).model_dump()
    if path == "/state":
        return LOCAL_ENV.state_dict()
    raise ValueError(f"Unsupported path: {path}")


def post(path, payload):
    url = f"{ENV_SERVER_URL}{path}"
    global USE_LOCAL_ENV

    if USE_LOCAL_ENV:
        return local_post(path, payload)

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except (RequestException, ValueError) as exc:
        USE_LOCAL_ENV = True
        print(
            f"[DEBUG] API server unavailable at {ENV_SERVER_URL}. Falling back to local environment. error={exc}",
            file=sys.stderr,
            flush=True,
        )
        log_mode("local")
        return local_post(path, payload)


def default_plan(state):
    finance = extract_finance_snapshot(state["user_input"])
    monthly_goal_savings = finance["monthly_goal_savings"]
    monthly_investment_amount = finance["monthly_investment_amount"]
    estimated_months = finance["estimated_months"]
    target_name = finance["target_name"]
    topics = ", ".join(finance["financial_topics"]) or "basic finance terms"
    return {
        "goal": f"Manage monthly money for {target_name} and answer questions about {topics}",
        "monthly_salary": finance["monthly_salary"],
        "monthly_expenses": finance["monthly_expenses"],
        "target_amount": finance["target_amount"],
        "monthly_surplus": finance["monthly_surplus"],
        "financial_topics": finance["financial_topics"],
        "plan": [
            f"Monthly salary is {int(finance['monthly_salary'])} and expenses are {int(finance['monthly_expenses'])}, leaving a surplus of {int(finance['monthly_surplus'])}",
            f"Keep {int(finance['monthly_buffer'])} as a safety buffer and allocate {int(finance['monthly_emergency_savings'])} toward emergency savings",
            f"Direct {int(monthly_goal_savings)} per month toward {target_name} and place {int(monthly_investment_amount)} in SIP, fixed deposit, or recurring deposit",
            "Review expenses every month, reduce non-essential spending, and increase investments when salary rises",
        ],
        "tools": finance["investment_ideas"],
        "timeline": (
            f"Estimated time to reach the target is about {estimated_months} months "
            f"if you keep saving and investing consistently."
        ),
        "monthly_goal_savings": monthly_goal_savings,
        "monthly_investment_amount": monthly_investment_amount,
        "estimated_months": estimated_months,
    }


def extract_amounts(user_input):
    return [float(match.replace(",", "")) for match in re.findall(r"(\d[\d,]*)\s*rupees", user_input, flags=re.IGNORECASE)]


def detect_topics(user_input):
    text = user_input.lower()
    known_topics = []
    if "sip" in text:
        known_topics.append("SIP")
    if "sebi" in text:
        known_topics.append("SEBI")
    if "fixed deposit" in text:
        known_topics.append("Fixed Deposit")
    if "recurring deposit" in text:
        known_topics.append("Recurring Deposit")
    if "emergency" in text:
        known_topics.append("Emergency Fund")
    return known_topics


def detect_target_name(user_input):
    text = user_input.lower()
    if "bike" in text:
        return "bike purchase"
    if "house" in text:
        return "house down payment"
    if "emergency fund" in text:
        return "emergency fund"
    if "target" in text:
        return "financial target"
    return "financial goal"


def extract_finance_snapshot(user_input):
    amounts = extract_amounts(user_input)
    monthly_salary = amounts[0] if len(amounts) > 0 else 0.0
    monthly_expenses = amounts[1] if len(amounts) > 1 else 0.0
    target_amount = amounts[2] if len(amounts) > 2 else 0.0
    target_name = detect_target_name(user_input)

    if target_amount <= 0 and "emergency fund" in user_input.lower():
        target_amount = monthly_expenses * 6

    monthly_surplus = max(monthly_salary - monthly_expenses, 0.0)
    monthly_buffer = round(monthly_surplus * 0.10, 2)
    monthly_emergency_savings = round(monthly_surplus * 0.20, 2) if "emergency" in user_input.lower() else 0.0
    remaining_surplus = max(monthly_surplus - monthly_buffer - monthly_emergency_savings, 0.0)
    monthly_goal_savings = round(remaining_surplus * 0.70, 2)
    monthly_investment_amount = round(max(remaining_surplus - monthly_goal_savings, 0.0), 2)
    monthly_target_contribution = max(monthly_goal_savings + monthly_investment_amount, 1.0)
    estimated_months = int(math.ceil(target_amount / monthly_target_contribution)) if target_amount > 0 else 0
    financial_topics = detect_topics(user_input)

    investment_ideas = []
    if "SIP" in financial_topics:
        investment_ideas.append("SIP mutual fund for long-term wealth building")
    if "Fixed Deposit" in financial_topics:
        investment_ideas.append("Fixed deposit for safer and predictable returns")
    if "Recurring Deposit" in financial_topics:
        investment_ideas.append("Recurring deposit for disciplined monthly saving")
    if not investment_ideas:
        investment_ideas = [
            "SIP mutual fund for long-term growth",
            "Fixed deposit or recurring deposit for safer savings",
            "Expense tracker to monitor monthly spending",
        ]
    else:
        investment_ideas.append("Expense tracker to monitor monthly spending")

    return {
        "monthly_salary": monthly_salary,
        "monthly_expenses": monthly_expenses,
        "target_amount": target_amount,
        "monthly_surplus": monthly_surplus,
        "monthly_buffer": monthly_buffer,
        "monthly_emergency_savings": monthly_emergency_savings,
        "monthly_goal_savings": monthly_goal_savings,
        "monthly_investment_amount": monthly_investment_amount,
        "estimated_months": estimated_months,
        "financial_topics": financial_topics,
        "target_name": target_name,
        "investment_ideas": investment_ideas,
    }


def build_messages(state):
    finance = extract_finance_snapshot(state["user_input"])
    return [
        {
            "role": "system",
            "content": (
                "You are helping solve a finance management planning environment. "
                "Return only valid JSON with keys: goal, monthly_salary, monthly_expenses, target_amount, "
                "monthly_surplus, financial_topics, plan, tools, timeline, monthly_goal_savings, "
                "monthly_investment_amount, estimated_months. "
                "goal must be a short string. plan must be a list of 4 concise steps. "
                "tools must be a list of 3 to 5 items. timeline must be a short string. "
                "Include practical guidance about salary, expenses, savings, target amount, investing, deposits, "
                "SIP, emergency fund, and estimated timeline. Use the provided numeric values exactly."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Difficulty: {state['difficulty']}\n"
                f"User input: {state['user_input']}\n"
                f"Feedback: {state['feedback']}\n"
                f"Computed finance values: {json.dumps(finance)}\n"
                "Produce the planning JSON now. The plan should help manage salary, expenses, goal savings, and "
                "investment or deposit ideas with an estimated target-achievement timeline."
            ),
        },
    ]


def generate_plan_with_llm(state):
    if not API_KEY:
        raise RuntimeError("API_KEY is not set.")

    deterministic = default_plan(state)
    client = get_openai_client()
    response = client.chat.completions.create(
        model=MODEL_NAME,
        response_format={"type": "json_object"},
        messages=build_messages(state),
        temperature=0.2,
    )
    content = response.choices[0].message.content or "{}"
    plan = json.loads(content)

    return {
        "goal": str(plan.get("goal", deterministic["goal"])).strip(),
        "monthly_salary": deterministic["monthly_salary"],
        "monthly_expenses": deterministic["monthly_expenses"],
        "target_amount": deterministic["target_amount"],
        "monthly_surplus": deterministic["monthly_surplus"],
        "financial_topics": deterministic["financial_topics"],
        "plan": [str(item).strip() for item in plan.get("plan", []) if str(item).strip()] or deterministic["plan"],
        "tools": [str(item).strip() for item in plan.get("tools", []) if str(item).strip()] or deterministic["tools"],
        "timeline": str(plan.get("timeline", deterministic["timeline"])).strip(),
        "monthly_goal_savings": deterministic["monthly_goal_savings"],
        "monthly_investment_amount": deterministic["monthly_investment_amount"],
        "estimated_months": deterministic["estimated_months"],
    }


def build_actions(state):
    try:
        plan_data = generate_plan_with_llm(state)
        log_mode("proxy")
    except Exception as exc:
        print(
            f"[DEBUG] LLM planning failed. Falling back to deterministic planner. error={exc}",
            file=sys.stderr,
            flush=True,
        )
        plan_data = default_plan(state)
        log_mode("deterministic")

    return [
        {
            "action_type": "identify_goal",
            "content": {
                "goal": plan_data["goal"],
                "monthly_salary": plan_data["monthly_salary"],
                "monthly_expenses": plan_data["monthly_expenses"],
                "target_amount": plan_data["target_amount"],
                "monthly_surplus": plan_data["monthly_surplus"],
                "financial_topics": plan_data["financial_topics"],
            },
        },
        {"action_type": "generate_plan", "content": plan_data["plan"]},
        {"action_type": "suggest_tools", "content": plan_data["tools"]},
        {
            "action_type": "set_timeline",
            "content": {
                "timeline": plan_data["timeline"],
                "monthly_goal_savings": plan_data["monthly_goal_savings"],
                "monthly_investment_amount": plan_data["monthly_investment_amount"],
                "estimated_months": plan_data["estimated_months"],
            },
        },
        {"action_type": "finalize", "content": "done"},
    ]


def run_task(task_name):
    log_start(task_name)
    rewards = []
    final_score = MIN_TASK_SCORE

    state = post("/reset", {"task_name": task_name})
    steps = build_actions(state)

    success = False
    step_num = 0

    for action in steps:
        step_num += 1
        result = post("/step", action)
        reward = result["reward"]
        done = result["done"]
        error = result.get("error")
        rewards.append(reward)

        log_step(step_num, action["action_type"], reward, done, error)

        if done:
            final_score = normalize_task_score_for_output(reward)
            success = final_score >= 0.7
            break

    if rewards and step_num > 0 and not success:
        final_score = normalize_task_score_for_output(rewards[-1])

    log_end(success, step_num, final_score, rewards)


if __name__ == "__main__":
    for task in TASKS:
        run_task(task)
