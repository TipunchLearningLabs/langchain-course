"""Job search agent using a model hosted by Groq."""

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq

from common import MAX_SEARCHES, run_in_terminal, search
from schemas import JobSearchResponse

# Groq also limits this model to 8000 tokens per minute.
MODEL = "openai/gpt-oss-120b"
MAX_REQUESTS_PER_MINUTE = 10  # Groq on_demand tier limit for this model

rate_limiter = InMemoryRateLimiter(
    requests_per_second=MAX_REQUESTS_PER_MINUTE / 60,
    max_bucket_size=1,  # no burst: requests are evenly spaced
)
llm = ChatGroq(model=MODEL, rate_limiter=rate_limiter, max_retries=5)
agent = create_agent(
    model=llm,
    tools=[search],
    # Limit only "search": the structured response is also a tool call.
    middleware=[ToolCallLimitMiddleware(tool_name="search", run_limit=MAX_SEARCHES)],
    response_format=ToolStrategy(JobSearchResponse),
)

if __name__ == "__main__":
    run_in_terminal(agent)
