from dataclasses import dataclass

import feedparser
import httpx

from src.ingestion.feed_extractor import (
    FeedItem,
    extract_feed_items,
)


@dataclass
class FeedFetchResult:
    feed_url: str
    items: list[FeedItem]
    error: str | None = None


def candidate_feed_urls(
    source_url: str,
) -> list[str]:
    """
    Generate common RSS/Atom endpoints.

    We try several conventional endpoints instead
    of assuming that every website uses the same one.
    """

    base = source_url.rstrip("/")

    candidates = [
        f"{base}/feed/",
        f"{base}/feed",
        f"{base}/rss/",
        f"{base}/rss",
        f"{base}/atom.xml",
        f"{base}/rss.xml",
        f"{base}/feed.xml",
    ]

    # Remove duplicates while preserving order.
    return list(
        dict.fromkeys(candidates)
    )


async def fetch_feed(
    feed_url: str,
    timeout: float = 15.0,
) -> FeedFetchResult:

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "Chrome/151.0 Safari/537.36"
        ),
        "Accept": (
            "application/rss+xml, "
            "application/atom+xml, "
            "application/xml, "
            "text/xml, "
            "*/*"
        ),
    }

    try:

        async with httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=True,
            headers=headers,
        ) as client:

            response = await client.get(
                feed_url
            )

    except httpx.HTTPError as error:

        return FeedFetchResult(
            feed_url=feed_url,
            items=[],
            error=str(error),
        )

    if response.status_code >= 400:

        return FeedFetchResult(
            feed_url=feed_url,
            items=[],
            error=(
                f"HTTP {response.status_code}"
            ),
        )

    try:

        items = extract_feed_items(
            response.content
        )

    except Exception as error:

        return FeedFetchResult(
            feed_url=feed_url,
            items=[],
            error=str(error),
        )

    return FeedFetchResult(
        feed_url=feed_url,
        items=items,
        error=None,
    )


async def discover_feed(
    source_url: str,
) -> FeedFetchResult | None:
    """
    Try common RSS/Atom endpoints until a feed
    containing actual items is found.
    """

    for feed_url in candidate_feed_urls(
        source_url
    ):

        result = await fetch_feed(
            feed_url
        )

        if result.items:

            return result

    return None