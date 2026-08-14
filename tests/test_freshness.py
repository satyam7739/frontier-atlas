from datetime import datetime, timedelta, timezone

from src.ingestion.freshness import (
    is_within_24_hours,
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

    # --------------------------------
    # 1 hour old
    # --------------------------------

    recent = (
        now
        - timedelta(hours=1)
    )

    assert is_within_24_hours(
        recent,
        now=now,
    ) is True

    # --------------------------------
    # Exactly 24 hours old
    # --------------------------------

    exactly_24 = (
        now
        - timedelta(hours=24)
    )

    assert is_within_24_hours(
        exactly_24,
        now=now,
    ) is True

    # --------------------------------
    # 24 hours + 1 second
    # --------------------------------

    old = (
        now
        - timedelta(
            hours=24,
            seconds=1,
        )
    )

    assert is_within_24_hours(
        old,
        now=now,
    ) is False

    # --------------------------------
    # Future timestamp
    # --------------------------------

    future = (
        now
        + timedelta(hours=1)
    )

    assert is_within_24_hours(
        future,
        now=now,
    ) is False

    # --------------------------------
    # Missing timestamp
    # --------------------------------

    assert is_within_24_hours(
        None,
        now=now,
    ) is False

    print()
    print(
        "========== FRESHNESS =========="
    )

    print(
        "1 HOUR OLD: PASS"
    )

    print(
        "24 HOURS OLD: PASS"
    )

    print(
        "24 HOURS + 1 SECOND: PASS"
    )

    print(
        "FUTURE DATE: PASS"
    )

    print(
        "MISSING DATE: PASS"
    )

    print()
    print(
        "FRESHNESS TEST: PASS"
    )


if __name__ == "__main__":
    main()