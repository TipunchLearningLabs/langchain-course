from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

MODEL="openai/gpt-oss-120b"
MAX_REQUESTS_PER_MINUTE = 10  # Groq on_demand tier limit for this model
# The whole history is resent on every turn: these two reduce token usage, as
# Groq also limits this model to 8000 tokens per minute.
MAX_SEARCHES = 3
MAX_CHARS_PER_RESULT = 800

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
    middleware=[ToolCallLimitMiddleware(run_limit=MAX_SEARCHES)],
)

def main():
    """main function"""
    print("Hello from langchain-course!")
    result = agent.invoke({"messages": [HumanMessage(content="search for 3 jobs postings for an ai engineer using langchain in Guadeloupe area on linkedin or france travail or other and list their details if you do not find tell me, always answer in french")]})
    for message in result["messages"]:
        message.pretty_print()

if __name__ == "__main__":
    main()
