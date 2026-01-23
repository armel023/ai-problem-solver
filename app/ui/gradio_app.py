from __future__ import annotations

from typing import Any, Dict, List

import gradio as gr

from app.solver.engine import build_initial_messages, solve_stream
from app.solver.todo_state import TodoState


def _format_todos_section(todos_report: str) -> str:
    """Format the todos report as a markdown section."""
    return "### Tasks / Todos\n\n" + (todos_report or "_No tasks yet._")


def create_app() -> gr.Blocks:
    """
    Build and return the Gradio Blocks application.
    """
    with gr.Blocks(title="AI Problem Solver") as demo:
        gr.Markdown(
            """
            ## AI Problem Solver

            Describe your problem in natural language. The AI will:

            - break it down into clear, actionable tasks
            - manage a todo list while working
            """
        )

        # State management
        messages_state = gr.State(build_initial_messages())
        todo_state = gr.State(TodoState())

        # UI Components
        with gr.Row():
            with gr.Column(scale=3):
                chat = gr.Chatbot(
                    label="Conversation",
                    height=400,
                )
                user_input = gr.Textbox(
                    placeholder="Describe your problem here...",
                    lines=3,
                    show_label=False,
                )
                with gr.Row():
                    send_btn = gr.Button("Solve", variant="primary")
                    clear_btn = gr.Button("Clear")

            with gr.Column(scale=2):
                todos_md = gr.Markdown(_format_todos_section("_No tasks yet._"))

        # Event Handlers
        @gr.on(
            triggers=[send_btn.click, user_input.submit],
            inputs=[user_input, chat, messages_state, todo_state],
            outputs=[chat, messages_state, todo_state, todos_md, user_input],
        )
        def handle_submit(
            user_message: str,
            chat_history: List[Dict[str, str]],
            messages: List[Dict[str, Any]],
            state: TodoState,
        ):
            """Handle problem submission and solve it with streaming updates."""
            state.todos = []
            state.completed = []
            messages = build_initial_messages()

            if not user_message.strip():
                # No-op if the user didn't type anything.
                return (
                    chat_history,
                    messages,
                    state,
                    _format_todos_section(state.report() if state else "_No tasks yet._"),
                    "",
                )

            chat_history = list(chat_history or [])
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append({"role": "assistant", "content": "Working…"})

            # Immediately yield UI state so the user sees we're processing.
            yield (
                chat_history,
                messages,
                state,
                _format_todos_section(state.report() if state else "_No tasks yet._"),
                "",
            )

            for update in solve_stream(user_message, messages=messages, todo_state=state):
                messages = update["messages"]
                state = update["todo_state"]
                todos_report = update["todos_report"]
                solution_text = update["solution"]

                if update.get("status") == "done":
                    # Update the last assistant message with the final solution.
                    if chat_history and chat_history[-1].get("role") == "assistant":
                        chat_history[-1]["content"] = solution_text
                    else:
                        chat_history.append({"role": "assistant", "content": solution_text})

                    yield (
                        chat_history,
                        messages,
                        state,
                        _format_todos_section(todos_report),
                        "",
                    )
                else:
                    # While working: update todos panel.
                    yield (
                        chat_history,
                        messages,
                        state,
                        _format_todos_section(todos_report),
                        "",
                    )

        @gr.on(
            triggers=[clear_btn.click],
            inputs=[],
            outputs=[chat, messages_state, todo_state, todos_md, user_input],
        )
        def handle_clear():
            """Clear all state and reset the UI."""
            new_messages = build_initial_messages()
            new_state = TodoState()
            empty_chat: List[Dict[str, str]] = []
            return (
                empty_chat,
                new_messages,
                new_state,
                _format_todos_section("_No tasks yet._"),
                "",
            )

    return demo

