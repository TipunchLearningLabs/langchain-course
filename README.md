# Job search agent

A LangChain agent that searches the web for job postings in Guadeloupe and answers in French.
It comes in two versions, one per model provider, with a Streamlit interface to run either one.

## Quick start

You need [uv](https://docs.astral.sh/uv/), a [Tavily](https://tavily.com) API key for the web search,
and at least one provider:

- **Groq**: a [Groq](https://console.groq.com) API key
- **Ollama**: [Ollama](https://ollama.com) running locally

1. Install the dependencies:

   ```bash
   uv sync
   ```

2. Set the API keys in your shell, or in a `.envrc` file (ignored by git) if you use direnv:

   ```bash
   export TAVILY_API_KEY="your-tavily-key"
   export GROQ_API_KEY="your-groq-key"  # Groq only
   ```

3. For Ollama, download the model:

   ```bash
   ollama pull llama3.2:3b
   ```

4. Start the interface:

   ```bash
   uv run streamlit run app.py
   ```

Open <http://localhost:8501>, choose a provider, enter a profile such as `data analyst`, and select **Search**.

## Run an agent from the terminal

Each script also runs on its own, with the profile set in its `PROFILE` constant:

```bash
uv run main-with-groq.py
uv run main-with-ollama.py
```

## Files

| File | Role |
|---|---|
| `app.py` | Streamlit interface |
| `main-with-groq.py` | Agent using Groq (`openai/gpt-oss-120b`) |
| `main-with-ollama.py` | Agent using Ollama (`llama3.2:3b`) |
| `schemas.py` | Structure of the answer, shared by both agents |
| `docs/adr/` | Architecture decision records |

## Why two separate agents?

The two scripts duplicate code on purpose: this is a learning project, and keeping them apart makes it easy
to compare how each provider changes the agent. [ADR 0001](docs/adr/0001-keep-agents-separate.md) explains
the decision and when to revisit it.
