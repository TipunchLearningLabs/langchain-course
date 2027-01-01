# ADR 0001: Keep the Groq and Ollama agents in separate files

- **Status**: Superseded by [ADR 0002](0002-share-common-agent-code.md)
- **Date**: 2026-12-31

## Context

The project has two job search agents, `main-with-groq.py` and `main-with-ollama.py`.
They duplicate the search prompt, the `search` tool, the search limit and the `main()` function.

They differ where the providers do:

| | Groq | Ollama |
|---|---|---|
| Model | `openai/gpt-oss-120b`, hosted | `llama3.2:3b`, local |
| Main constraint | Requests and tokens per minute | Small model, limited context |
| Handling | Rate limiter, retries, truncated search results | `num_ctx`, temperature 0, search forced before the answer |
| Structured output | `ToolStrategy` | `ProviderStrategy` |

This is a learning project: seeing how each provider changes the agent matters more than removing duplication.

## Decision

Keep one complete, runnable script per provider, and accept the duplication for now.

Two things are shared:

- `schemas.py`, so both agents return the same structure.
- `app.py`, which imports the selected script and uses its `SEARCH_PROMPT` and `agent`.
  It contains no agent logic.

## Consequences

- Each script reads from top to bottom, and the two can be compared side by side.
- One agent can change without breaking the other.
- A change to the prompt or the `search` tool must be made in both files, which may drift apart.
- Both scripts must keep exposing `SEARCH_PROMPT` (with a `profile` variable) and `agent`, or the interface breaks.
- The hyphens in the file names require `importlib` in `app.py`.

## When to revisit

Refactor when one of these happens:

- A third provider is added.
- The same change keeps being made in both files.
- More search settings, such as the location, become configurable.

A likely direction is a shared module for the prompt and the `search` tool, plus one function per provider
that builds its agent. Record that choice in a new ADR, and mark this one as superseded by it.
