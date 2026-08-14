import re
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, timezone


RELATIVE_PATTERN = re.compile(
    r"^\s*(\d+)\s+"
    r"(minute|minutes|hour|hours|day|days|"
    r"week|weeks)\s+ago\s*$",
    re.IGNORECASE,
)


def normalize_date(
    value: datetime | str | None,
    *,
    now: datetime | None = None,
) -> str | None:
    """
    Convert an absolute, relative, RSS/RFC date,
    or datetime object into UTC ISO-8601 format.

    Supports:
        datetime object
        2026-08-10T12:00:00Z
        2026-08-10
        2 hours ago
        30 minutes ago
        1 day ago
        Fri, 14 Aug 2026 10:30:00 +0000
    """

    if now is None:
        now = datetime.now(timezone.utc)

    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    else:
        now = now.astimezone(timezone.utc)

    # --------------------------------
    # Already a datetime
    # --------------------------------

    if isinstance(value, datetime):

        if value.tzinfo is None:
            value = value.replace(
                tzinfo=timezone.utc
            )
        else:
            value = value.astimezone(
                timezone.utc
            )

        return value.isoformat()

    # --------------------------------
    # String date
    # --------------------------------

    if not isinstance(value, str):
        return None

    value = value.strip()

    if not value:
        return None

    # --------------------------------
    # Relative date
    # --------------------------------

    match = RELATIVE_PATTERN.match(value)

    if match:

        amount = int(match.group(1))
        unit = match.group(2).lower()

        if unit.startswith("minute"):

            result = now - timedelta(
                minutes=amount
            )

        elif unit.startswith("hour"):

            result = now - timedelta(
                hours=amount
            )

        elif unit.startswith("day"):

            result = now - timedelta(
                days=amount
            )

        elif unit.startswith("week"):

            result = now - timedelta(
                weeks=amount
            )

        else:
            return None

        return result.isoformat()

    # --------------------------------
    # ISO date/time
    # --------------------------------

    normalized = value

    if normalized.endswith("Z"):
        normalized = (
            normalized[:-1]
            + "+00:00"
        )

    try:

        parsed = datetime.fromisoformat(
            normalized
        )

    except ValueError:

        parsed = None

    if parsed is not None:

        if parsed.tzinfo is None:

            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        else:

            parsed = parsed.astimezone(
                timezone.utc
            )

        return parsed.isoformat()

    # --------------------------------
    # RFC-2822 / RSS date
    #
    # Example:
    # Fri, 14 Aug 2026 10:30:00 +0000
    # --------------------------------

    try:

        parsed = parsedate_to_datetime(
            value
        )

    except (
        TypeError,
        ValueError,
        OverflowError,
    ):

        parsed = None

    if parsed is not None:

        if parsed.tzinfo is None:

            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        else:

            parsed = parsed.astimezone(
                timezone.utc
            )

        return parsed.isoformat()

    # --------------------------------
    # Date-only format
    # --------------------------------

    try:

        parsed_date = datetime.strptime(
            value,
            "%Y-%m-%d",
        )

        parsed_date = parsed_date.replace(
            tzinfo=timezone.utc
        )

        return parsed_date.isoformat()

    except ValueError:

        return None