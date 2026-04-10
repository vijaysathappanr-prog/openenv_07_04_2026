---
<<<<<<< HEAD
title: Openenv
emoji: 📈
colorFrom: gray
colorTo: pink
sdk: docker
pinned: false
---

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
=======
title: Aadil_env
emoji: 🚀
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
app_port: 7860
startup_duration_timeout: 1h
---

# Finance Management OpenEnv

## Environment variables

- `API_BASE_URL=https://api.openai.com/v1` for OpenAI client-based LLM calls
- `API_KEY=...` for the validator-provided LiteLLM proxy key
- `OPENAI_API_KEY=...` optional local fallback for manual runs
- `MODEL_NAME=gpt-4o-mini`
- `ENV_SERVER_URL=http://127.0.0.1:7860` for the local OpenEnv server used by `inference.py`

## Notes

The environment keeps the same reset-step-finalize structure, but the project concept is now personal finance management. It now stores and evaluates finance-specific values such as monthly salary, monthly expenses, target amount, monthly surplus, monthly goal savings, monthly investment allocation, finance topics like SIP and SEBI, and estimated months to reach the target.
>>>>>>> a0ed0a5bde0ff5359842ea4158f56662116b11d4
