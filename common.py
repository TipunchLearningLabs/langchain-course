"""Code shared by the job search agents, whatever their provider."""

from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_tavily import TavilySearch
from langgraph.graph.state import CompiledStateGraph

from schemas import JobSearchResponse

# The whole history is resent on every turn: these two reduce token usage.
MAX_SEARCHES = 3
MAX_CHARS_PER_RESULT = 800

DEFAULT_PROFILE = "ai engineer"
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
        f"{r['title']}\n{r['url']}\n{r['content'][:MAX_CHARS_PER_RESULT]}"
        for r in response["results"]
    )


def run_search(agent: CompiledStateGraph, profile: str) -> JobSearchResponse | str:
    """Run the search, returning plain text if the model gave no structured response."""
    prompt = SEARCH_PROMPT.format(profile=profile)
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
    return result.get("structured_response") or result["messages"][-1].text


def run_in_terminal(agent: CompiledStateGraph) -> None:
    """Run the search with the default profile and print the answer."""
    print("Search in progress >>>>>")
    result = run_search(agent, DEFAULT_PROFILE)
    print(result if isinstance(result, str) else result.model_dump_json(indent=2))
