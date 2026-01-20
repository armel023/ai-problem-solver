import os

from dotenv import load_dotenv

# Load environment variables from a .env file if present.
# This keeps API keys and other secrets out of source control.
load_dotenv(override=True)


OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.2")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0"))


SYSTEM_PROMPT = (
    "You are a helpful problem-solving assistant. "
    "When given a problem, break it down into clear, actionable tasks (todos). "
    "Use the available tools to create and complete todos before providing a concise, "
    "well-structured final solution for the user."
)

