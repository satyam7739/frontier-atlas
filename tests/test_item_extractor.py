from src.ingestion.item_extractor import (
    extract_items,
)


HTML = """
<html>
<body>

<article>
    <a href="/article-one">
        New AI Startup Raises Funding
    </a>

    <time datetime="2026-08-11T10:00:00+00:00">
        2 hours ago
    </time>

    <p>
        Example article content.
    </p>
</article>

<article>
    <a href="/article-two">
        New AI Product Released
    </a>

    <time datetime="2026-08-11T09:00:00+00:00">
        3 hours ago
    </time>

    <p>
        Example product content.
    </p>
</article>

</body>
</html>
"""


def main():

    items = extract_items(
        HTML,
        "https://example.com",
    )

    print()
    print(
        "========== ITEM EXTRACTION =========="
    )

    print(
        "TOTAL ITEMS:",
        len(items),
    )

    for item in items:

        print()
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

    assert len(items) == 2

    assert (
        items[0].url
        == "https://example.com/article-one"
    )

    assert (
        items[1].url
        == "https://example.com/article-two"
    )

    assert (
        items[0].published_at
        is not None
    )

    assert (
        items[1].published_at
        is not None
    )

    print()
    print(
        "ITEM EXTRACTION TEST: PASS"
    )


if __name__ == "__main__":
    main()