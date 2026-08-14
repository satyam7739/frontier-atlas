from datetime import (
    datetime,
    timedelta,
    timezone,
)


FRESHNESS_WINDOW = timedelta(
    hours=24
)


def ensure_utc(
    value: datetime | str,
) -> datetime:
    """
    Convert a datetime or ISO timestamp string
    into a timezone-aware UTC datetime.
    """

    # --------------------------------
    # Already a datetime
    # --------------------------------

    if isinstance(
        value,
        datetime,
    ):

        if value.tzinfo is None:

            return value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(
            timezone.utc
        )

    # --------------------------------
    # ISO timestamp string
    # --------------------------------

    if isinstance(
        value,
        str,
    ):

        value = value.strip()

        if not value:
            raise ValueError(
                "Empty datetime string"
            )

        value = value.replace(
            "Z",
            "+00:00",
        )

        parsed = datetime.fromisoformat(
            value
        )

        if parsed.tzinfo is None:

            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return parsed.astimezone(
            timezone.utc
        )

    raise TypeError(
        "published_at must be a datetime "
        "or ISO datetime string"
    )


def is_within_24_hours(
    published_at: datetime | str | None,
    *,
    now: datetime | str | None = None,
) -> bool:
    """
    Return True only when the publication time
    is within the previous 24 hours.
    """

    if published_at is None:
        return False

    try:

        published_at = ensure_utc(
            published_at
        )

    except (
        TypeError,
        ValueError,
    ):

        return False

    if now is None:

        now = datetime.now(
            timezone.utc
        )

    try:

        now = ensure_utc(
            now
        )

    except (
        TypeError,
        ValueError,
    ):

        return False

    # --------------------------------
    # Future timestamps are invalid
    # --------------------------------

    if published_at > now:
        return False

    age = now - published_at

    return age <= FRESHNESS_WINDOW


def is_within_hours(
    published_at: datetime | str | None,
    hours: int = 24,
    *,
    now: datetime | str | None = None,
) -> bool:
    """
    Return True when the publication time
    is within the previous number of hours.
    """

    if published_at is None:
        return False

    try:

        published_at = ensure_utc(
            published_at
        )

    except (
        TypeError,
        ValueError,
    ):

        return False

    if now is None:

        now = datetime.now(
            timezone.utc
        )

    try:

        now = ensure_utc(
            now
        )

    except (
        TypeError,
        ValueError,
    ):

        return False

    if hours < 0:
        return False

    # --------------------------------
    # Future timestamps are invalid
    # --------------------------------

    if published_at > now:
        return False

    age = now - published_at

    return age <= timedelta(
        hours=hours
    )