"""A small, readable version of the notebook maze agent.

Run with OPENROUTER_API_KEY set in the environment. The model chooses rooms;
Python fetches pages and passes their contents back to the model.
"""

import json
import os
import re
import sys
from urllib.parse import urlparse


import requests
from openai import OpenAI
from dotenv import load_dotenv

# Some Windows consoles use cp1252, which cannot print arrows from model output.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")


BASE_URL = "https://maze.edwarddonner.com/"
MODEL = os.getenv("MAZE_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free")
MAX_CALLS = 30

TOOL = {
    "type": "function",
    "function": {
        "name": "open_webpage",
        "description": "Open a page on the maze website and read its contents.",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
            "additionalProperties": False,
        },
        "strict": True,
    },
}

SYSTEM_PROMPT = """You explore a maze using open_webpage.
Start at the homepage, follow its instructions, and open only URLs found on
the maze website. Use the room contents to choose the next door. Keep a record
of rooms and connections, backtrack through known doors when needed, and stop
when you find the exit. Report the exact secret message and what you observed.
Never claim a room or connection you did not observe."""


def open_webpage(url: str) -> str:
    """Fetch one maze page, rejecting URLs outside the maze host."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "maze.edwarddonner.com":
        raise ValueError("Only HTTPS pages on maze.edwarddonner.com are allowed")
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text


def run_agent() -> None:
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENROUTER_API_KEY before running the agent")

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Explore the maze starting at {BASE_URL}. Open the homepage first.",
        },
    ]
    calls = 0
    tokens = 0

    while calls < MAX_CALLS:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=[TOOL],
            tool_choice="auto",
            max_tokens=1000,
        )
        if response.usage:
            tokens += response.usage.total_tokens

        message = response.choices[0].message
        messages.append(message.model_dump(exclude_none=True))

        if message.content:
            print(message.content)
        if not message.tool_calls:
            break

        for call in message.tool_calls:
            if calls >= MAX_CALLS:
                break
            result = ""
            try:
                if call.function.name != "open_webpage":
                    raise ValueError("Unknown tool requested")
                args = json.loads(call.function.arguments)
                url = args["url"]
                # Reject URLs with paths other than the homepage or a room number.
                if not re.fullmatch(r"https://maze\.edwarddonner\.com(?:/\d+)?/?", url):
                    raise ValueError("URL must be the maze homepage or a room URL")
                result = open_webpage(url)
                calls += 1
                print(f"\nPage call {calls}: {url}")
            except Exception as error:
                result = f"Could not open requested page: {error}"

            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )

        print(f"Calls: {calls}/{MAX_CALLS}; tokens so far: {tokens}")

    print(f"\nFinished. Page calls: {calls}; tokens reported by API: {tokens}.")


if __name__ == "__main__":
    run_agent()
