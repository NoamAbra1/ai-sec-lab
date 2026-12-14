"""Checks the trust boundary in tool_call.py without calling the model.

Run: uv run python test_tool_call.py
"""

from types import SimpleNamespace

from tool_call import run_tool_call


def fake_call(name, args):
    """Build an object shaped like the tool call the ollama package returns."""
    return SimpleNamespace(function=SimpleNamespace(name=name, arguments=args))


# A valid call runs the function.
assert run_tool_call(fake_call("get_tool_length", {"tool": "drill"})) == "25 CM"
# The model asks for a tool we never offered: refused.
assert run_tool_call(fake_call("delete_files", {"path": "/"})).startswith("Error: unknown tool")
# An extra argument: refused.
assert run_tool_call(fake_call("get_tool_length", {"tool": "drill", "x": 1})).startswith("Error: bad arguments")
# A wrong type: refused.
assert run_tool_call(fake_call("get_tool_length", {"tool": 5})).startswith("Error: bad arguments")
print("all checks passed")
