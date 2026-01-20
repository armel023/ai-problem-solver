from app.ui.gradio_app import create_app


def main() -> None:
    """
    Entrypoint for the AI Problem Solver application.
    """
    app = create_app()
    app.launch()


if __name__ == "__main__":
    main()

