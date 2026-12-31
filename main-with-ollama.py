from collections.abc import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelRequest,
    ModelResponse,
    ToolCallLimitMiddleware,
    wrap_model_call,
)
from langchain.agents.structured_output import ProviderStrategy
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama
from langchain_tavily import TavilySearch

from schemas import JobSearchResponse

# The model must support tools (check with `ollama show <model>`): gemma3 does not.
MODEL = "llama3.2:3b"
MAX_SEARCHES = 3  # stops a small model from searching in a loop

PROFILE = "ai engineer"
SEARCH_PROMPT = PromptTemplate.from_template(
    "search for 3 job postings for the profile '{profile}' using langchain "
    "in Guadeloupe area on linkedin or france travail or other and list their details. "
    "If you do not find any, tell me. Always answer in french"
)

tavily = TavilySearch(max_results=3)


# Expose only the query: given the full TavilySearch schema, the model may pick
# filters (time_range, search_depth) that return irrelevant results.
@tool
def search(query: str) -> str:
    """
    Tool that searches over internet
    Args:
        query: The query to search for
    Returns:
        The search results
    """
    print(f"Searching for {query}")
    response = tavily.invoke({"query": query})
    if isinstance(response, str):  # Tavily returns a message when nothing is found
        return response
    if "error" in response:  # Tavily returns its exceptions instead of raising them
        print(f"Tavily search failed: {response['error']!r}")
        return f"The search failed: {response['error']}"
    return "\n\n".join(
        f"{r['title']}\n{r['url']}\n{r['content']}" for r in response["results"]
    )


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
        ToolCallLimitMiddleware(tool_name="search", run_limit=MAX_SEARCHES),
        search_before_answering,
    ],
    response_format=ProviderStrategy(JobSearchResponse),
)


def main():
    """main function"""
    print("Search in progress >>>>>")
    prompt = SEARCH_PROMPT.format(profile=PROFILE)
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
    response = result.get("structured_response")
    if response is None:  # the model answered in plain text instead
        print(result["messages"][-1].content)
        return
    print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
