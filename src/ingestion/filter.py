from datetime import datetime

from src.ingestion.freshness import (
    is_within_hours,
)

from src.ingestion.models import (
    SourceType,
)

from src.ingestion.rules import (
    get_rule,
)


def should_ingest(
    source_type: SourceType,
    published_at: str | None,
    *,
    now: datetime | None = None,
) -> bool:
    """
    Determine whether an item should enter
    the ingestion pipeline.
    """

    rule = get_rule(
        source_type
    )

    # Sources without a freshness requirement
    # can be ingested without a publication date.
    if rule.freshness_hours is None:

        if (
            rule.require_published_date
            and not published_at
        ):
            return False

        return True

    # Freshness-required sources must have
    # a publication date.
    if (
        rule.require_published_date
        and not published_at
    ):
        return False

    return is_within_hours(
        published_at,
        hours=rule.freshness_hours,
        now=now,
    )