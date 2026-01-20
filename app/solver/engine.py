from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional

from openai import OpenAI

from app.config import OPENAI_MODEL, OPENAI_TEMPERATURE, SYSTEM_PROMPT
from app.solver.todo_state import TodoState
from app.solver.tools import get_tools, handle_tool_calls
from app.utils.console import show


client = OpenAI()


def build_initial_messages() -> List[Dict[str, Any]]:
    """
    Base system message to steer the model towards task breakdown + solution.
    """
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]


def solve(
    problem_text: str,
    messages: Optional[List[Dict[str, Any]]] = None,
    todo_state: Optional[TodoState] = None,
) -> Dict[str, Any]:
    """
    Run the problem solver loop using OpenAI's Chat Completions with tools.

    Returns a dict containing:
      - messages: full chat history
      - todo_state: the final TodoState object
      - todos_report: markdown-formatted todos
      - solution: final solution text
    """
    if messages is None:
        messages = build_initial_messages()

    if todo_state is None:
        todo_state = TodoState()

    messages = list(messages)  # shallow copy so we don't mutate caller state
    todo_state = todo_state  # explicit to satisfy type-checkers

    messages.append({"role": "user", "content": problem_text})

    done = False
    last_response = None

    while not done:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=get_tools(),
            reasoning_effort="none",
            temperature=OPENAI_TEMPERATURE,
        )
        last_response = response
        choice = response.choices[0]
        finish_reason = choice.finish_reason

        if finish_reason == "tool_calls":
            message = choice.message
            tool_calls = message.tool_calls or []
            messages.append(message)
            tool_results = handle_tool_calls(tool_calls, todo_state)
            messages.extend(tool_results)
        else:
            done = True

    assistant_message = last_response.choices[0].message
    messages.append(assistant_message)

    solution_text = assistant_message.content or ""
    todos_report = todo_state.report()

    # Log to console for debugging / CLI usage.
    show(todos_report)
    show(solution_text)

    return {
        "messages": messages,
        "todo_state": todo_state,
        "todos_report": todos_report,
        "solution": solution_text,
    }


def solve_stream(
    problem_text: str,
    messages: Optional[List[Dict[str, Any]]] = None,
    todo_state: Optional[TodoState] = None,
) -> Iterator[Dict[str, Any]]:
    """
    Streaming version of `solve(...)`.

    Yields incremental snapshots after each tool-call round, then yields the final
    solution snapshot at completion.
    """
    if messages is None:
        messages = build_initial_messages()

    if todo_state is None:
        todo_state = TodoState()

    messages = list(messages)  # shallow copy so we don't mutate caller state

    messages.append({"role": "user", "content": problem_text})

    # Emit initial state immediately (useful for UI to show "working" state).
    yield {
        "messages": messages,
        "todo_state": todo_state,
        "todos_report": todo_state.report(),
        "solution": "",
        "status": "working",
    }

    done = False
    last_response = None

    while not done:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=get_tools(),
            reasoning_effort="none",
            temperature=OPENAI_TEMPERATURE,
        )
        last_response = response
        choice = response.choices[0]
        finish_reason = choice.finish_reason

        if finish_reason == "tool_calls":
            message = choice.message
            tool_calls = message.tool_calls or []
            messages.append(message)
            tool_results = handle_tool_calls(tool_calls, todo_state)
            messages.extend(tool_results)

            yield {
                "messages": messages,
                "todo_state": todo_state,
                "todos_report": todo_state.report(),
                "solution": "",
                "status": "working",
            }
        else:
            done = True

    assistant_message = last_response.choices[0].message
    messages.append(assistant_message)

    solution_text = assistant_message.content or ""
    todos_report = todo_state.report()

    # Log to console for debugging / CLI usage.
    show(todos_report)
    show(solution_text)

    yield {
        "messages": messages,
        "todo_state": todo_state,
        "todos_report": todos_report,
        "solution": solution_text,
        "status": "done",
    }

