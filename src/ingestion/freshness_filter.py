from datetime import (
    datetime,
)

from src.ingestion.models import (
    SourceType,
)

from src.ingestion.freshness import (
    is_within_24_hours,
)


def should_accept_record(
    source_type: SourceType,
    published_at: datetime | str | None,
    *,
    now: datetime | str | None = None,
) -> bool:
    """
    Apply freshness rules based on source type.

    News and Jobs:
        Must be <= 24 hours old.

    Other source types:
        Accepted without this freshness rule.
    """

    if source_type in (
        SourceType.NEWS,
        SourceType.JOBS,
    ):

        return is_within_24_hours(
            published_at,
            now=now,
        )

    return True