"""W2: make the local model answer one tool call.

Flow: ask a question -> model requests a tool -> we validate and run it ->
send the result back -> model writes the final answer.
"""

import json
import sys

from ollama import chat

MODEL = "qwen3:8b"


def get_tool_length(tool: str) -> str:
    """Return the length of a workshop tool, or "Unknown"."""
    lengths = {
        "hammer": "10 CM",
        "drill": "25 CM",
        "spatula": "18 CM",
    }
    return lengths.get(tool.lower(), "Unknown")


# What the model reads about the tool. Written by hand so we see exactly what
# goes into the prompt: this text is the attack surface for tool poisoning (W19).
GET_TOOL_LENGTH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_tool_length",
        "description": "Get the length of a workshop tool, such as a hammer or a drill.",
        "parameters": {
            "type": "object",
            "properties": {
                "tool": {"type": "string", "description": "The tool name, e.g. hammer"},
            },
            "required": ["tool"],
        },
    },
}

# Allowlist: the only functions the model's output can cause to run.
AVAILABLE_TOOLS = {"get_tool_length": get_tool_length}


def run_tool_call(call) -> str:
    """Validate one tool call from the model, then run it.

    Errors are returned as text, not raised, so the model is told what went wrong.
    """
    name = call.function.name
    args = call.function.arguments
    func = AVAILABLE_TOOLS.get(name)
    if func is None:
        return f"Error: unknown tool {name!r}"
    # shortcut: this one tool's arguments are checked by hand; use jsonschema
    # validation against each tool's schema once there are several tools.
    if set(args) != {"tool"} or not isinstance(args["tool"], str):
        return f"Error: bad arguments {args!r}"
    return func(**args)


def main() -> int:
    messages = [{"role": "user", "content": "What is the length of a drill?"}]
    tools = [GET_TOOL_LENGTH_SCHEMA]

    # Request 1: the model decides whether it needs a tool.
    response = chat(model=MODEL, messages=messages, tools=tools, think=False)
    messages.append(response.message)

    if not response.message.tool_calls:
        print("FAIL: the model answered without calling a tool:")
        print(response.message.content)
        return 1

    # Every tool call needs its own result message, so handle all of them.
    for call in response.message.tool_calls:
        print(f"Tool call:    {call.function.name}({json.dumps(call.function.arguments)})")
        result = run_tool_call(call)
        print(f"Tool result:  {result}")
        messages.append({"role": "tool", "tool_name": call.function.name, "content": result})

    # Request 2: the model turns the tool result into an answer.
    final = chat(model=MODEL, messages=messages, tools=tools, think=False)
    print(f"Final answer: {final.message.content}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
