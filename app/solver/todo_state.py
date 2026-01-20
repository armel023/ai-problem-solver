from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class TodoState:
    """
    In-memory todo list state for a single problem-solving session.
    """

    todos: List[str] = field(default_factory=list)
    completed: List[bool] = field(default_factory=list)

    def add_todos(self, descriptions: List[str]) -> str:
        """Append new todos and return a formatted report."""
        if not descriptions:
            return self.report()

        self.todos.extend(descriptions)
        self.completed.extend([False] * len(descriptions))
        return self.report()

    def mark_complete(self, index: int, completion_notes: str) -> str:
        """
        Mark a todo as complete by 1-based index and return the updated report.
        """
        # Gracefully handle out-of-range indexes.
        if not (1 <= index <= len(self.todos)):
            return "No todo at this index.\n\n" + self.report()

        self.completed[index - 1] = True
        # We ignore completion_notes here for state, but the model still sees it
        # in the tool call arguments.
        return self.report()

    def report(self) -> str:
        """
        Return a markdown-formatted view of the todos.
        """
        if not self.todos:
            return "_No tasks yet._"

        lines: List[str] = []
        for i, (todo, done) in enumerate(zip(self.todos, self.completed), start=1):
            if done:
                # Green + strikethrough for completed items.
                lines.append(
                    f"- ✅ <span style=\"color: #16a34a;\"><s>Todo #{i}: {todo}</s></span>"
                )
            else:
                # Default styling for incomplete items.
                lines.append(f"- ⬜ Todo #{i}: {todo}")

        return "\n".join(lines)

