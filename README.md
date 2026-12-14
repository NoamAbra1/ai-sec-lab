# ai-sec-lab

My hands-on lab for learning AI security. Everything here runs locally, against a model on my own machine.

## tool_call.py

The first piece: getting a local model (qwen3:8b through Ollama) to call a Python function.

What I wanted to see for myself is that the model never actually runs anything. It just replies with something like "call `get_tool_length` with `tool=drill`", and my code decides whether that happens. A lot of agent attacks end up exploiting exactly that hand-off, so the script treats it as a trust boundary:

- only tools on an allowlist can run
- arguments get checked before the function is called
- if the model skips the tool, the script says so and exits with an error instead of quietly pretending it worked

The tool itself is deliberately boring (it looks up how long a hammer, drill or spatula is), so the plumbing is the interesting part.

### Running it

You need Ollama running locally with the model pulled:

```
ollama pull qwen3:8b
uv run tool_call.py
```

What I got:

```
Tool call:    get_tool_length({"tool": "drill"})
Tool result:  25 CM
Final answer: The length of a drill is typically around 25 cm.
```

Small models aren't consistent, so now and then it answers without calling the tool. That's what the `FAIL` path is for.

### Testing the checks

```
uv run python test_tool_call.py
```

This hands the validator fake tool calls (a tool that doesn't exist, an extra argument, the wrong type) without touching the model at all. You can't make a model misbehave on demand, but you can feed your own code a bad call directly.

## What's coming

More experiments as I work through the material: prompt injection against this same setup, MCP servers, and running a code tool inside a gVisor sandbox.
