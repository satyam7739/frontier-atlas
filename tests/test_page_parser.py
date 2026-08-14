from datetime import datetime, timezone

from src.ingestion.page_parser import (
    PageParser,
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

    html = """
    <html>

        <head>

            <title>
                Frontier AI
            </title>

            <meta
                name="description"
                content="AI tools for developers."
            >

            <meta
                property="article:published_time"
                content="2 hours ago"
            >

            <meta
                property="article:modified_time"
                content="30 minutes ago"
            >

            <link
                rel="canonical"
                href="/frontier-ai"
            >

        </head>

        <body>

            <main>

                <h1>
                    Frontier AI
                </h1>

                <p>
                    Frontier AI builds
                    AI tools for developers.
                </p>

            </main>

        </body>

    </html>
    """

    page = PageParser.parse(
        html,
        "https://example.com/article",
        now=fixed_now,
    )

    print()
    print(
        "========== PAGE PARSER =========="
    )

    print(
        "TITLE:",
        page.title,
    )

    print(
        "DESCRIPTION:",
        page.description,
    )

    print(
        "CANONICAL:",
        page.canonical_url,
    )

    print(
        "PUBLISHED:",
        page.published_at,
    )

    print(
        "MODIFIED:",
        page.modified_at,
    )

    print(
        "TEXT:",
        page.text,
    )

    assert (
        page.title
        == "Frontier AI"
    )

    assert (
        page.description
        == "AI tools for developers."
    )

    assert (
        page.canonical_url
        == "https://example.com/frontier-ai"
    )

    assert (
        page.published_at
        == "2026-08-11T10:00:00+00:00"
    )

    assert (
        page.modified_at
        == "2026-08-11T11:30:00+00:00"
    )

    assert (
        "AI tools for developers."
        in page.text
    )

    print()
    print(
        "PAGE PARSER TEST: PASS"
    )


if __name__ == "__main__":
    main()