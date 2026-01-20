from rich.console import Console


_console = Console()


def show(text: str) -> None:
    """
    Safely print rich-formatted text to the console, falling back to plain print
    if anything goes wrong.
    """
    try:
        _console.print(text)
    except Exception:
        print(text)

