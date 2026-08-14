from src.ingestion.feed_extractor import (
    extract_feed_items,
)


RSS = """<?xml version="1.0"?>

<rss version="2.0">

<channel>

<title>Example AI News</title>

<item>

<title>
New AI Model Released
</title>

<link>
https://example.com/ai-model
</link>

<pubDate>
Tue, 11 Aug 2026 10:00:00 GMT
</pubDate>

<description>
A new artificial intelligence model
was released today.
</description>

</item>

</channel>

</rss>
"""


def main():

    items = extract_feed_items(
        RSS
    )

    print()
    print(
        "========== FEED EXTRACTION =========="
    )

    print(
        "ITEMS:",
        len(items),
    )

    for item in items:

        print(
            "TITLE:",
            item.title,
        )

        print(
            "URL:",
            item.url,
        )

        print(
            "PUBLISHED:",
            item.published_at,
        )

    assert len(items) == 1

    assert (
        items[0].title
        == "New AI Model Released"
    )

    assert (
        items[0].url
        == "https://example.com/ai-model"
    )

    assert (
        items[0].published_at
        is not None
    )

    print()
    print(
        "FEED EXTRACTION TEST: PASS"
    )


if __name__ == "__main__":
    main()