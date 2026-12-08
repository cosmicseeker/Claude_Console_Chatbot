"""Claude Console Chatbot - a console chatbot built with the Claude Agent SDK.

Run:  python console_chatbot.py

Algorithm:
    Step 1: get the input from the user
    Step 2: prepare the message object
    Step 3: invoke the LLM
    Step 4: print it in the console [question and answer]
    Step 5: quit

How conversation memory works:
    ClaudeSDKClient keeps ONE session open for the whole chat, so every new
    question automatically sees the earlier turns. We don't keep a history
    list ourselves - the session is the history.
"""
from __future__ import annotations

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ClaudeSDKError,
    ResultMessage,
    TextBlock,
)

# ---------------------------------------------------------------- configuration
APP_DIR = Path(__file__).resolve().parent

# The Agent SDK does NOT read .env files itself; load_dotenv() copies the values
# into os.environ. The project keeps its own .env next to this file.
# load_dotenv never overwrites a variable that is already set.
load_dotenv(APP_DIR / ".env")

MODEL = os.environ.get("COURSE_MODEL") or None   # None = SDK default model
MAX_TURNS = 1                                    # plain chat: one model turn per question
SYSTEM_PROMPT = "You are a helpful assistant. Answer clearly and concisely."
EXIT_COMMANDS = {"exit", "quit", "bye"}


def build_options() -> ClaudeAgentOptions:
    """Agent options for a pure chat bot: no tools, no project settings."""
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        tools=[],                 # no built-in tools (no file/shell access)
        allowed_tools=[],
        setting_sources=[],       # ignore CLAUDE.md / local settings
        max_turns=MAX_TURNS,
        model=MODEL,
        cwd=str(APP_DIR),
    )


# ---------------------------------------------------------------- algorithm steps
def get_user_input() -> str:
    """Step 1: read a non-empty line from the user."""
    while True:
        text = input("You: ").strip()
        if text:
            return text
        print("(Please type a message, or 'exit' to quit.)")


def build_message(question: str) -> str:
    """Step 2: prepare the message object.

    With ClaudeSDKClient the message is the prompt text; the SDK wraps it as a
    user message and appends it to the ongoing session.
    """
    return question


async def invoke_llm(client: ClaudeSDKClient, message: str) -> str:
    """Step 3: send the message in the current session and collect the reply text."""
    await client.query(message)

    parts: list[str] = []
    error: str | None = None
    async for msg in client.receive_response():
        if isinstance(msg, AssistantMessage):
            text = "".join(b.text for b in msg.content if isinstance(b, TextBlock))
            if msg.error:                      # e.g. authentication_failed, rate_limit
                error = f"{msg.error}: {text}"
            else:
                parts.append(text)
        elif isinstance(msg, ResultMessage) and msg.is_error:
            error = error or f"agent run failed ({msg.subtype})"
    if error:
        raise ClaudeSDKError(error)
    return "".join(parts).strip() or "(no response)"


def print_conversation(answer: str) -> None:
    """Step 4: print the answer (the question is already on screen after 'You:')."""
    print(f"Bot: {answer}\n")


# ---------------------------------------------------------------- main loop
async def main() -> None:
    # Auth: an API key in .env wins; without one the SDK uses your Claude login.
    auth = "API key (.env)" if os.environ.get("ANTHROPIC_API_KEY") else "Claude login"

    print("Claude Console Chatbot (Claude Agent SDK)")
    print(f"Model: {MODEL or '(SDK default)'}   Auth: {auth}")
    print("Type 'exit', 'quit' or 'bye' to end.\n")

    async with ClaudeSDKClient(options=build_options()) as client:
        while True:
            try:
                question = await asyncio.to_thread(get_user_input)  # keep event loop free
            except (KeyboardInterrupt, EOFError):
                print("\nBot: Goodbye!")
                break

            # Step 5: quit
            if question.lower() in EXIT_COMMANDS:
                print("Bot: Goodbye!")
                break

            try:
                answer = await invoke_llm(client, build_message(question))
            except ClaudeSDKError as err:
                print(f"Bot: Sorry, something went wrong: {err}")
                if "authentication" in str(err):
                    print("     Check ANTHROPIC_API_KEY in .env, or remove it to use your Claude login.")
                    break                      # every later call would fail the same way
                print()
                continue

            print_conversation(answer)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot: Goodbye!")
