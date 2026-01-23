---
title: ai_problem_assistant
app_file: main.py
sdk: gradio
sdk_version: 6.3.0
---
## AI Problem Solver

This application lets you describe a problem in natural language. It uses the OpenAI API
to:

- break the problem down into clear, actionable tasks (todos)
- manage a todo list while working

The UI is built with Gradio and runs in your browser.

## Requirements

- Python >= 3.12
- An OpenAI-compatible API key

## Setup

1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:

```bash
pip install -e .
```

3. Create a `.env` file in the project root (same folder as `pyproject.toml`) and add:

```bash
OPENAI_API_KEY=your_openai_api_key_here
# Optional: override the default model and temperature
# OPENAI_MODEL=gpt-5.2
# OPENAI_TEMPERATURE=0.0
```

The OpenAI Python SDK will read `OPENAI_API_KEY` from your environment.

## Running the app

From the project root:

```bash
python main.py
```

Then open the URL printed in the terminal (typically `http://127.0.0.1:7860`) in your browser.

## Project structure

- `main.py` – application entrypoint; launches the Gradio app.
- `app/config.py` – configuration and environment variables (model name, temperature, system prompt).
- `app/utils/console.py` – console helper for rich/plain printing.
- `app/solver/todo_state.py` – todo list state and reporting.
- `app/solver/tools.py` – OpenAI tool definitions and dispatch.
- `app/solver/engine.py` – core problem-solving loop calling the OpenAI API.
- `app/ui/gradio_app.py` – Gradio Blocks UI (chat, todos).
- `problem_solver.py` – legacy compatibility wrapper around the new solver engine.

