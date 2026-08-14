from dataclasses import dataclass

from src.research.paper_fetcher import (
    PaperItem,
)


@dataclass
class GitHubEnrichment:
    repository: str | None
    url: str | None
    stars: int | None
    verified: bool


def apply_github_enrichment(
    record: dict,
    enrichment: GitHubEnrichment,
) -> dict:

    content = record.get(
        "content"
    )

    if not isinstance(
        content,
        dict,
    ):
        content = {}
        record["content"] = content

    content["github_url"] = (
        enrichment.url
    )

    content["github_stars"] = (
        enrichment.stars
    )

    content["github_verified"] = (
        enrichment.verified
    )

    return record