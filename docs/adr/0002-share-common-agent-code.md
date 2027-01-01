# ADR 0002: Share the common agent code

- **Status**: Accepted
- **Date**: 2027-01-01
- **Supersedes**: [ADR 0001](0001-keep-agents-separate.md)

## Context

ADR 0001 kept two complete scripts to compare the providers. That comparison is done, and the duplication
has a cost: the fix for Tavily errors had to be made in both files.

## Decision

Move the code that does not depend on the provider to `common.py`: the prompt, the `search` tool, the search
limit, and the functions that run a search and print it.

Keep one script per provider, containing only its model settings, its middleware and its structured output
strategy. Each script exposes an `agent`, which `app.py` imports.

There is no base class, factory or configuration file: two providers do not justify them.

## Consequences

- A change to the prompt or the `search` tool is made once, and applies to both agents.
- The scripts show only what differs between providers, but no longer read on their own.
- Search results are now cut to 800 characters for Ollama too, as they already were for Groq. This saves
  context for the small model, but may drop details at the end of a posting.
- `app.py` still uses `importlib`: the file names contain hyphens, and only the selected provider is loaded.
