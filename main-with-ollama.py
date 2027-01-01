"""Job search agent using a local Ollama model."""

from collections.abc import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelRequest,
    ModelResponse,
    ToolCallLimitMiddleware,
    wrap_model_call,
)
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import ToolMessage
from langchain_ollama import ChatOllama

from common import MAX_SEARCHES, run_in_terminal, search
from schemas import JobSearchResponse

# The model must support tools (check with `ollama show <model>`): gemma3 does not.
MODEL = "llama3.2:3b"


@wrap_model_call
def search_before_answering(
    request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
) -> ModelResponse:
    """
    Ask for the structured response only once a search has been made.
    Otherwise a small model skips the search and invents postings.
    """
    if not any(isinstance(m, ToolMessage) for m in request.messages):
        request = request.override(response_format=None)
    return handler(request)


llm = ChatOllama(
    model=MODEL,
    temperature=0,
    num_ctx=8192,  # must hold the history, the search results and the answer
)
agent = create_agent(
    model=llm,
    tools=[search],
    middleware=[
        # Stops a small model from searching in a loop.
        ToolCallLimitMiddleware(tool_name="search", run_limit=MAX_SEARCHES),
        search_before_answering,
    ],
    response_format=ProviderStrategy(JobSearchResponse),
)

if __name__ == "__main__":
    run_in_terminal(agent)
