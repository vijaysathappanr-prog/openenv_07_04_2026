from typing import Any

from fastapi import Body
from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel
import uvicorn

from my_env.env import FinanceManagementEnv

app = FastAPI(title="Finance Management Planning Environment", version="0.2.0")
env = FinanceManagementEnv()


class ResetRequest(BaseModel):
    task_name: str = "easy"


class StepRequest(BaseModel):
    action_type: str
    content: Any = ""


@app.get("/")
def root():
    return {"message": "Finance Management OpenEnv is running"}


@app.get("/reset")
def reset_get():
    state = env.reset("easy")
    return state.model_dump()


@app.post("/reset")
def reset_post(
    req: ResetRequest | None = Body(
        default=None,
        examples={
            "easy": {"summary": "Easy task", "value": {"task_name": "easy"}},
            "medium": {"summary": "Medium task", "value": {"task_name": "medium"}},
            "hard": {"summary": "Hard task", "value": {"task_name": "hard"}},
        },
    )
):
    task_name = "easy" if req is None else req.task_name
    state = env.reset(task_name)
    return state.model_dump()


@app.get("/state")
def get_state():
    if env.state is None:
        raise HTTPException(
            status_code=400,
            detail="Environment not initialized. Call /reset first.",
        )
    return env.state_dict()


@app.get("/step")
def step_get():
    return {
        "message": "Use POST /step with a JSON body containing action_type and content.",
        "state": None if env.state is None else env.state_dict(),
    }


@app.post("/step")
def step_post(
    req: dict[str, Any] | None = Body(
        default=None,
        examples={
            "identify_goal": {
                "summary": "Identify financial goal",
                "value": {
                    "action_type": "identify_goal",
                    "content": {
                        "goal": "Create a monthly savings plan and target-achievement strategy",
                        "monthly_salary": 50000,
                        "monthly_expenses": 32000,
                        "target_amount": 120000,
                        "monthly_surplus": 18000,
                        "financial_topics": ["SIP", "SEBI"],
                    },
                },
            },
            "generate_plan": {
                "summary": "Generate a draft finance plan",
                "value": {
                    "action_type": "generate_plan",
                    "content": [
                        "Calculate salary minus monthly expenses",
                        "Set aside emergency savings first",
                        "Invest part of surplus into SIP or safe deposits",
                        "Track progress monthly toward the target",
                    ],
                },
            },
            "set_timeline": {
                "summary": "Store savings split and estimated time",
                "value": {
                    "action_type": "set_timeline",
                    "content": {
                        "timeline": "Estimated time to reach the target is about 8 months if saving stays consistent.",
                        "monthly_goal_savings": 8820,
                        "monthly_investment_amount": 3780,
                        "estimated_months": 8,
                    },
                },
            },
        },
    )
):
    if req is None:
        raise HTTPException(
            status_code=400,
            detail="Request body is required. Provide action_type and content.",
        )

    action_type = str(req.get("action_type", "")).strip()
    if not action_type:
        raise HTTPException(
            status_code=400,
            detail="action_type is required.",
        )

    try:
        result = env.step(
            {
                "action_type": action_type,
                "content": req.get("content", ""),
            }
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result.model_dump()


def main():
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()
