"""
Legacy module kept for backwards compatibility.

This file now exposes a thin wrapper around the new solver engine
so it can still be imported or run from other scripts.
"""

from __future__ import annotations

from app.solver.engine import build_initial_messages, solve
from app.solver.todo_state import TodoState


def loop(messages=None) -> None:
    """
    Run the problem solver once using the shared engine.
    """
    if messages is None:
        messages = build_initial_messages()

    problem_text = "Describe your problem here."
    result = solve(problem_text, messages=messages, todo_state=TodoState())
    # This function mainly exists to keep the original API surface.
    return result
