from pydantic import BaseModel, Field


class JobPosting(BaseModel):
    """A job posting found in the search results."""

    title: str = Field(description="Job title, as written in the posting")
    company: str | None = Field(default=None, description="Hiring company, null if unknown")
    location: str | None = Field(default=None, description="Job location, null if unknown")
    description: str = Field(description="Short summary of the job, in French")
    url: str = Field(description="Source URL, copied exactly from the search results")


class JobSearchResponse(BaseModel):
    """Final answer to the job search. Use only facts from the search results."""

    summary: str = Field(
        description="Short conclusion in French, saying so if nothing matches the request"
    )
    postings: list[JobPosting] = Field(
        description="Postings located in the requested area, empty if there are none"
    )
