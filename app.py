"""Streamlit interface to run the job search with either agent."""

import importlib
import logging
from types import ModuleType

import streamlit as st

from schemas import JobPosting, JobSearchResponse

logger = logging.getLogger(__name__)

AGENT_MODULES = {
    "Groq": "main-with-groq",
    "Ollama": "main-with-ollama",
}
DEFAULT_PROFILE = "ai engineer"


def load_agent_module(provider: str) -> ModuleType:
    """Import the agent script of the given provider."""
    # The hyphens in the file names rule out a regular import statement.
    # Python caches the module, so the agent is only built on the first search.
    return importlib.import_module(AGENT_MODULES[provider])


def run_search(provider: str, profile: str) -> JobSearchResponse | str:
    """Run the search, returning plain text if the model gave no structured response."""
    module = load_agent_module(provider)
    prompt = module.SEARCH_PROMPT.format(profile=profile)
    result = module.agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    return result.get("structured_response") or result["messages"][-1].text


def show_posting(posting: JobPosting) -> None:
    """Display one job posting."""
    with st.container(border=True):
        st.subheader(posting.title)
        st.caption(
            f"{posting.company or 'Unknown company'} · "
            f"{posting.location or 'Unknown location'}"
        )
        st.write(posting.description)
        st.link_button("View posting", posting.url)


def show_result(result: JobSearchResponse | str) -> None:
    """Display the answer of the agent."""
    if isinstance(result, str):
        st.warning("The model did not return a structured response.")
        st.write(result)
        return
    st.write(result.summary)
    for posting in result.postings:
        show_posting(posting)


def main() -> None:
    """Render the page."""
    st.set_page_config(page_title="Job search agent")
    st.title("Job search agent")

    with st.form("search"):
        provider = st.radio("Provider", list(AGENT_MODULES), horizontal=True)
        profile = st.text_input("Profile", value=DEFAULT_PROFILE).strip()
        submitted = st.form_submit_button("Search", type="primary")

    if not submitted:
        return
    if not profile:
        st.error("Enter a profile to search for.")
        return

    try:
        with st.spinner(f"Searching with {provider}..."):
            result = run_search(provider, profile)
    # Missing API key, Ollama not running, rate limit...
    except Exception as error:
        logger.exception("The search with %s failed", provider)
        st.error(f"The search with {provider} failed: {error}")
        return
    show_result(result)


if __name__ == "__main__":
    main()
