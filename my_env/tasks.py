TASKS = {
    "easy": {
        "task_id": "easy",
        "difficulty": "easy",
        "user_input": (
            "My monthly salary is 30000 rupees. My monthly expenses are around 18000 rupees. "
            "I want to know what SIP and SEBI mean and how to save money for an emergency fund."
        ),
        "expected_goal": "Create a monthly finance plan with savings guidance and explain SIP and SEBI",
        "expected_keywords": ["salary", "expenses", "savings", "SIP", "SEBI", "emergency fund"],
        "expected_financials": {
            "salary": 30000,
            "expenses": 18000,
            "target_amount": 108000,
            "monthly_surplus": 12000,
        },
        "feedback": ""
    },
    "medium": {
        "task_id": "medium",
        "difficulty": "medium",
        "user_input": (
            "My salary is 50000 rupees per month. Rent, food, travel, and bills come to 32000 rupees. "
            "I want to buy a bike worth 120000 rupees. Suggest how much I can save monthly, where I can invest "
            "or deposit money, and approximately how long it may take."
        ),
        "expected_goal": "Create a structured salary management and goal-based savings plan",
        "expected_keywords": ["salary", "expenses", "target", "monthly savings", "investment", "deposit", "timeline"],
        "expected_financials": {
            "salary": 50000,
            "expenses": 32000,
            "target_amount": 120000,
            "monthly_surplus": 18000,
        },
        "feedback": "Make the plan more structured and show an estimated time to reach the target."
    },
    "hard": {
        "task_id": "hard",
        "difficulty": "hard",
        "user_input": (
            "I earn 65000 rupees monthly and spend about 38000 rupees. I want to build a house down payment fund "
            "of 600000 rupees. I also want advice on SIP, fixed deposit, and how to divide money between expenses, "
            "emergency savings, and investments. Give a realistic estimated time."
        ),
        "expected_goal": "Create a personalized long-term finance management roadmap for a major savings target",
        "expected_keywords": ["salary", "expenses", "emergency", "SIP", "fixed deposit", "investment", "estimated time"],
        "expected_financials": {
            "salary": 65000,
            "expenses": 38000,
            "target_amount": 600000,
            "monthly_surplus": 27000,
        },
        "feedback": "Need realistic target planning, better monthly allocation, and safer investment suggestions."
    }
}
