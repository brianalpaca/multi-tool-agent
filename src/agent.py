import anthropic
import json
import math
import datetime
import httpx
from typing import Any

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-6"

# --- Tool definitions ---
tools = [
    {
        "name": "calculator",
        "description": "Evaluate a math expression. Supports +, -, *, /, **, sqrt, log, sin, cos.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math expression to evaluate, e.g. 'sqrt(144) + 2**10'"}
            },
            "required": ["expression"]
        }
    },
    {
        "name": "get_current_time",
        "description": "Return current UTC time and date.",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "web_search_mock",
        "description": "Search the web for information (mock — returns a canned result for demo). In production, wire to SerpAPI or Brave Search.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "summarize_text",
        "description": "Summarize a block of text in 3 bullet points.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to summarize"},
                "max_bullets": {"type": "integer", "description": "Max bullet points (default 3)", "default": 3}
            },
            "required": ["text"]
        }
    }
]

# --- Tool implementations ---
def calculator(expression: str) -> str:
    safe_globals = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    safe_globals.update({"__builtins__": {}})
    try:
        result = eval(expression, safe_globals)
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def get_current_time() -> str:
    now = datetime.datetime.now(datetime.UTC)
    return now.strftime("%Y-%m-%d %H:%M:%S UTC")


def web_search_mock(query: str) -> str:
    return (
        f"[MOCK SEARCH RESULT for '{query}']\n"
        "Result 1: Wikipedia overview of the topic — broad background, definitions.\n"
        "Result 2: Recent news article from 2025 covering latest developments.\n"
        "Result 3: Stack Overflow answer with practical implementation details.\n"
        "(Wire to SerpAPI/Brave Search for real results.)"
    )


def summarize_text(text: str, max_bullets: int = 3) -> str:
    lines = [s.strip() for s in text.split(".") if s.strip()]
    bullets = lines[:max_bullets]
    return "\n".join(f"• {b}." for b in bullets)


def dispatch_tool(name: str, inputs: dict[str, Any]) -> str:
    if name == "calculator":
        return calculator(inputs["expression"])
    elif name == "get_current_time":
        return get_current_time()
    elif name == "web_search_mock":
        return web_search_mock(inputs["query"])
    elif name == "summarize_text":
        return summarize_text(inputs["text"], inputs.get("max_bullets", 3))
    else:
        return f"Unknown tool: {name}"


# --- Agentic loop ---
def run_agent(user_message: str, verbose: bool = True, history: list[dict] | None = None) -> str:
    messages = list(history) if history else []
    messages.append({"role": "user", "content": user_message})
    system = (
        "You are a helpful assistant with access to tools. "
        "Use tools when they improve accuracy. Think step by step."
    )

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=system,
            tools=tools,
            messages=messages,
        )

        if verbose:
            print(f"\n[Agent] stop_reason={response.stop_reason}")

        # Collect all tool uses in this response turn
        tool_uses = [b for b in response.content if b.type == "tool_use"]
        text_blocks = [b for b in response.content if b.type == "text"]

        # Print any text
        for block in text_blocks:
            if verbose:
                print(f"[Agent] {block.text}")

        # No tool calls → done
        if response.stop_reason == "end_turn" and not tool_uses:
            final = " ".join(b.text for b in text_blocks)
            return final

        if not tool_uses:
            final = " ".join(b.text for b in text_blocks)
            return final

        # Append assistant turn
        messages.append({"role": "assistant", "content": response.content})

        # Execute tools and build tool_result blocks
        tool_results = []
        for tool_use in tool_uses:
            result = dispatch_tool(tool_use.name, tool_use.input)
            if verbose:
                print(f"[Tool] {tool_use.name}({tool_use.input}) → {result}")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": result,
            })

        messages.append({"role": "user", "content": tool_results})


if __name__ == "__main__":
    queries = [
        "What is the square root of 1764 plus 2 to the power of 8?",
        "What time is it right now?",
        "Search the web for 'best practices for RAG pipelines' and summarize what you find.",
    ]
    for q in queries:
        print(f"\n{'='*60}\nQ: {q}\n{'='*60}")
        answer = run_agent(q)
        print(f"\nFinal: {answer}")
