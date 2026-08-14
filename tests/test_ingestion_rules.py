from datetime import datetime, timezone

from src.ingestion.filter import (
    should_ingest,
)

from src.ingestion.models import (
    SourceType,
)


def main():

    now = datetime(
        2026,
        8,
        11,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    recent = (
        "2026-08-11T10:00:00+00:00"
    )

    old = (
        "2026-08-09T10:00:00+00:00"
    )

    # --------------------------------
    # News
    # --------------------------------

    assert should_ingest(
        SourceType.NEWS,
        recent,
        now=now,
    ) is True

    assert should_ingest(
        SourceType.NEWS,
        old,
        now=now,
    ) is False

    # --------------------------------
    # Jobs
    # --------------------------------

    assert should_ingest(
        SourceType.JOBS,
        recent,
        now=now,
    ) is True

    assert should_ingest(
        SourceType.JOBS,
        old,
        now=now,
    ) is False

    # --------------------------------
    # Research
    # --------------------------------

    assert should_ingest(
        SourceType.RESEARCH,
        recent,
        now=now,
    ) is True

    # --------------------------------
    # Startup
    # --------------------------------

    assert should_ingest(
        SourceType.STARTUPS,
        None,
        now=now,
    ) is True

    # --------------------------------
    # Product
    # --------------------------------

    assert should_ingest(
        SourceType.PRODUCTS,
        None,
        now=now,
    ) is True

    # --------------------------------
    # Missing News date
    # --------------------------------

    assert should_ingest(
        SourceType.NEWS,
        None,
        now=now,
    ) is False

    print(
        "INGESTION RULES TEST: PASS"
    )


if __name__ == "__main__":
    main()