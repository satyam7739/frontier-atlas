from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import feedparser


@dataclass
class FeedItem:
    title: str
    url: str
    published_at: datetime | None
    text: str


def _parse_date(
    value: str | None,
) -> datetime | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    value = value.strip()

    if not value:
        return None

    # ISO-8601
    try:

        parsed = datetime.fromisoformat(
            value.replace(
                "Z",
                "+00:00",
            )
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return parsed.astimezone(
            timezone.utc
        )

    except ValueError:
        pass

    # RFC-822 / RSS date
    try:

        parsed = parsedate_to_datetime(
            value
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return parsed.astimezone(
            timezone.utc
        )

    except (
        TypeError,
        ValueError,
    ):
        return None


def extract_feed_items(
    content: str | bytes,
) -> list[FeedItem]:

    if not content:
        return []

    feed = feedparser.parse(
        content
    )

    results = []

    seen_urls = set()

    for entry in feed.entries:

        title = (
            entry.get(
                "title",
                "",
            )
            .strip()
        )

        url = (
            entry.get(
                "link",
                "",
            )
            .strip()
        )

        if not title:
            continue

        if not url:
            continue

        if url in seen_urls:
            continue

        # --------------------------------
        # Publication date
        # --------------------------------

        published_at = None

        published = entry.get(
            "published"
        )

        if published:
            published_at = _parse_date(
                published
            )

        if published_at is None:

            updated = entry.get(
                "updated"
            )

            if updated:
                published_at = _parse_date(
                    updated
                )

        # --------------------------------
        # Content
        # --------------------------------

        text_parts = [
            title
        ]

        summary = entry.get(
            "summary"
        )

        if isinstance(
            summary,
            str,
        ):
            text_parts.append(
                summary
            )

        description = entry.get(
            "description"
        )

        if isinstance(
            description,
            str,
        ):
            text_parts.append(
                description
            )

        text = " ".join(
            part.strip()
            for part in text_parts
            if part
        )

        results.append(
            FeedItem(
                title=title,
                url=url,
                published_at=published_at,
                text=text,
            )
        )

        seen_urls.add(url)

    return results