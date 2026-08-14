from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid5

from src.research.paper_fetcher import (
    PaperItem,
)

from src.research.paper_deduplicator import (
    normalize_paper_url,
)


def to_iso8601(
    value: datetime | None,
) -> str | None:

    if value is None:
        return None

    if value.tzinfo is None:
        value = value.replace(
            tzinfo=timezone.utc
        )

    return (
        value.astimezone(
            timezone.utc
        )
        .isoformat()
        .replace(
            "+00:00",
            "Z",
        )
    )


def build_research_record(
    paper: PaperItem,
    *,
    github_url: str | None = None,
    github_stars: int | None = None,
    github_verified: bool = False,
) -> dict:

    # ========================================================
    # CANONICAL PAPER URL
    # ========================================================

    canonical_url = normalize_paper_url(
        paper.paper_url
    )

    if not canonical_url:
        raise ValueError(
            "Paper must contain a valid paper_url"
        )

    # ========================================================
    # DETERMINISTIC RECORD ID
    # ========================================================
    #
    # The record ID is now generated from the canonical URL.
    #
    # Therefore:
    #
    # /abs/2608.07460
    # /abs/2608.07460v1
    # /abs/2608.07460v2
    #
    # all produce the same record ID.
    # ========================================================

    record_id = str(
        uuid5(
            NAMESPACE_URL,
            canonical_url,
        )
    )

    # ========================================================
    # COLLECTION TIMESTAMP
    # ========================================================

    collected_at = (
        datetime.now(
            timezone.utc
        )
        .isoformat()
        .replace(
            "+00:00",
            "Z",
        )
    )

    # ========================================================
    # BUILD RECORD
    # ========================================================

    return {
        "recordId": record_id,

        "schemaVersion": "1.0",

        "recordType": "RESEARCH_PAPER",

        "source": {
            "name": paper.source,
            "url": canonical_url,
        },

        "content": {
            "title": paper.title,

            "authors": paper.authors,

            "paper_url": canonical_url,

            "github_url": github_url,

            "github_stars": github_stars,

            "github_verified": (
                github_verified
            ),

            "published_date": to_iso8601(
                paper.published_date
            ),
        },

        "llm": {
            "provider": "structured-source"
        },

        "processing": {
            "status": "VALIDATED"
        },

        "collectedAt": collected_at,
    }