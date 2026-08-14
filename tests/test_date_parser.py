from datetime import datetime, timezone

from src.ingestion.date_parser import (
    normalize_date,
)


def main():

    fixed_now = datetime(
        2026,
        8,
        11,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    # --------------------------------
    # Relative: hours
    # --------------------------------

    result = normalize_date(
        "2 hours ago",
        now=fixed_now,
    )

    print(
        "2 HOURS:",
        result,
    )

    assert (
        result
        == "2026-08-11T10:00:00+00:00"
    )

    # --------------------------------
    # Relative: minutes
    # --------------------------------

    result = normalize_date(
        "30 minutes ago",
        now=fixed_now,
    )

    print(
        "30 MINUTES:",
        result,
    )

    assert (
        result
        == "2026-08-11T11:30:00+00:00"
    )

    # --------------------------------
    # Relative: days
    # --------------------------------

    result = normalize_date(
        "1 day ago",
        now=fixed_now,
    )

    print(
        "1 DAY:",
        result,
    )

    assert (
        result
        == "2026-08-10T12:00:00+00:00"
    )

    # --------------------------------
    # ISO timestamp
    # --------------------------------

    result = normalize_date(
        "2026-08-10T15:30:00Z",
        now=fixed_now,
    )

    print(
        "ISO:",
        result,
    )

    assert (
        result
        == "2026-08-10T15:30:00+00:00"
    )

    # --------------------------------
    # Date only
    # --------------------------------

    result = normalize_date(
        "2026-08-10",
        now=fixed_now,
    )

    print(
        "DATE:",
        result,
    )

    assert (
        result
        == "2026-08-10T00:00:00+00:00"
    )

    # --------------------------------
    # Invalid date
    # --------------------------------

    result = normalize_date(
        "not a date",
        now=fixed_now,
    )

    print(
        "INVALID:",
        result,
    )

    assert result is None

    print()
    print(
        "DATE PARSER TEST: PASS"
    )


if __name__ == "__main__":
    main()