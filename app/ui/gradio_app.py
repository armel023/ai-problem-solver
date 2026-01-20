from __future__ import annotations

from typing import Any, Dict, List

import gradio as gr

from app.solver.engine import build_initial_messages, solve
from app.solver.todo_state import TodoState


def _format_todos_section(todos_report: str) -> str:
    return "### Tasks / Todos\n\n" + (todos_report or "_No tasks yet._")


def _format_solution_section(solution: str) -> str:
    return "### Solution\n\n" + (solution or "_No solution yet._")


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
            - present a concise, well-structured solution
            """
        )

        messages_state = gr.State(build_initial_messages())
        todo_state = gr.State(TodoState())
        solution_state = gr.State("")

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
                solution_md = gr.Markdown(_format_solution_section("_No solution yet._"))

        def _handle_submit(
            user_message: str,
            chat_history: List[Dict[str, str]],
            messages: List[Dict[str, Any]],
            state: TodoState,
            current_solution: str,
        ):
            if not user_message.strip():
                # No-op if the user didn't type anything.
                return (
                    chat_history,
                    messages,
                    state,
                    _format_todos_section(state.report() if state else "_No tasks yet._"),
                    _format_solution_section(current_solution),
                    current_solution,
                    "",
                )

            state = state or TodoState()

            result = solve(user_message, messages=messages, todo_state=state)

            messages = result["messages"]
            state = result["todo_state"]
            todos_report = result["todos_report"]
            solution_text = result["solution"]

            chat_history = list(chat_history or [])
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append({"role": "assistant", "content": solution_text})

            return (
                chat_history,
                messages,
                state,
                _format_todos_section(todos_report),
                _format_solution_section(solution_text),
                solution_text,
                "",
            )

        def _handle_clear():
            new_messages = build_initial_messages()
            new_state = TodoState()
            empty_chat: List[Dict[str, str]] = []
            empty_solution = ""
            return (
                empty_chat,
                new_messages,
                new_state,
                _format_todos_section(new_state.report()),
                _format_solution_section(empty_solution),
                empty_solution,
                "",
            )

        # Wire interactions
        submit_outputs = [
            chat,
            messages_state,
            todo_state,
            todos_md,
            solution_md,
            solution_state,
            user_input,
        ]

        send_btn.click(
            _handle_submit,
            inputs=[user_input, chat, messages_state, todo_state, solution_state],
            outputs=submit_outputs,
        )

        user_input.submit(
            _handle_submit,
            inputs=[user_input, chat, messages_state, todo_state, solution_state],
            outputs=submit_outputs,
        )

        clear_btn.click(
            _handle_clear,
            inputs=[],
            outputs=submit_outputs,
        )

    return demo

