from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List

from .todo_state import TodoState


create_todos_json: Dict[str, Any] = {
    "name": "create_todos",
    "description": "Add new todos from a list of descriptions and return the full list.",
    "parameters": {
        "type": "object",
        "properties": {
            "descriptions": {
                "type": "array",
                "items": {"type": "string"},
                "title": "Descriptions",
            }
        },
        "required": ["descriptions"],
        "additionalProperties": False,
    },
}


mark_complete_json: Dict[str, Any] = {
    "name": "mark_complete",
    "description": (
        "Mark complete the todo at the given position (starting from 1) "
        "and return the full list."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "index": {
                "description": "The 1-based index of the todo to mark as complete.",
                "title": "Index",
                "type": "integer",
            },
            "completion_notes": {
                "description": (
                    "Notes about how you completed the todo, in a form that could "
                    "be shown to the user."
                ),
                "title": "Completion Notes",
                "type": "string",
            },
        },
        "required": ["index", "completion_notes"],
        "additionalProperties": False,
    },
}


def get_tools() -> List[Dict[str, Any]]:
    """
    Return the list of tool definitions for the OpenAI Chat Completions API.
    """
    return [
        {"type": "function", "function": create_todos_json},
        {"type": "function", "function": mark_complete_json},
    ]


def handle_tool_calls(tool_calls: Iterable[Any], todo_state: TodoState) -> List[Dict[str, Any]]:
    """
    Execute tool calls from the model and return the messages to append
    back into the chat history.
    """
    results: List[Dict[str, Any]] = []

    for tool_call in tool_calls:
        tool_name = getattr(tool_call.function, "name", "")
        raw_args = getattr(tool_call.function, "arguments", "{}") or "{}"
        arguments = json.loads(raw_args)

        if tool_name == "create_todos":
            result = todo_state.add_todos(**arguments)
        elif tool_name == "mark_complete":
            result = todo_state.mark_complete(**arguments)
        else:
            # Unknown tool: return a no-op message so the model can recover.
            result = "Unknown tool called."

        results.append(
            {
                "role": "tool",
                "content": result,
                "tool_call_id": tool_call.id,
            }
        )

    return results

