from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

from schemas import JobSearchResponse

MODEL="openai/gpt-oss-120b"
MAX_REQUESTS_PER_MINUTE = 10  # Groq on_demand tier limit for this model
# The whole history is resent on every turn: these two reduce token usage, as
# Groq also limits this model to 8000 tokens per minute.
MAX_SEARCHES = 3
MAX_CHARS_PER_RESULT = 800

PROFILE = "ai engineer"
SEARCH_PROMPT = PromptTemplate.from_template(
    "search for 3 job postings for the profile '{profile}' using langchain "
    "in Guadeloupe area on linkedin or france travail or other and list their details. "
    "If you do not find any, tell me. Always answer in french"
)

tavily = TavilySearch(max_results=3)

# Expose only the query: given the full TavilySearch schema, the model picks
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

rate_limiter = InMemoryRateLimiter(
    requests_per_second=MAX_REQUESTS_PER_MINUTE / 60,
    max_bucket_size=1,  # no burst: requests are evenly spaced
)
llm = ChatGroq(model=MODEL, rate_limiter=rate_limiter, max_retries=5)
tools = [search]
agent = create_agent(
    model=llm,
    tools=tools,
    # Limit only "search": the structured response is also a tool call.
    middleware=[ToolCallLimitMiddleware(tool_name="search", run_limit=MAX_SEARCHES)],
    response_format=ToolStrategy(JobSearchResponse),
)

def main():
    """main function"""
    print("Hello from langchain-course!")
    prompt = SEARCH_PROMPT.format(profile=PROFILE)
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
    response = result.get("structured_response")
    if response is None:  # the model answered in plain text instead
        print(result["messages"][-1].content)
        return
    print(response.model_dump_json(indent=2))

if __name__ == "__main__":
    main()
