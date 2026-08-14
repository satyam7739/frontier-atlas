from datetime import datetime, timezone

from src.research.paper_fetcher import (
    PaperItem,
)

from src.research.paper_record import (
    build_research_record,
)


def main():

    paper = PaperItem(
        title="Example AI Research Paper",
        authors=[
            "Author One",
            "Author Two",
        ],
        paper_url=(
            "https://arxiv.org/abs/1234.5678"
        ),
        published_date=datetime(
            2026,
            8,
            11,
            tzinfo=timezone.utc,
        ),
        summary="Example research paper.",
        source="arXiv",
    )

    record = build_research_record(
        paper,
        github_url=(
            "https://github.com/"
            "example/research"
        ),
        github_stars=123,
    )

    print()
    print(
        "========== RESEARCH RECORD =========="
    )

    print(
        "TYPE:",
        record["recordType"],
    )

    print(
        "TITLE:",
        record["content"]["title"],
    )

    print(
        "AUTHORS:",
        record["content"]["authors"],
    )

    print(
        "PAPER URL:",
        record["content"]["paper_url"],
    )

    print(
        "GITHUB URL:",
        record["content"]["github_url"],
    )

    print(
        "GITHUB STARS:",
        record["content"]["github_stars"],
    )

    print(
        "PUBLISHED:",
        record["content"]["published_date"],
    )

    assert (
        record["recordType"]
        == "RESEARCH_PAPER"
    )

    assert (
        record["content"]["title"]
        == "Example AI Research Paper"
    )

    assert len(
        record["content"]["authors"]
    ) == 2

    assert (
        record["content"]["paper_url"]
        .startswith("https://")
    )

    assert (
        record["content"]["github_stars"]
        == 123
    )

    print()
    print(
        "RESEARCH RECORD TEST: PASS"
    )


if __name__ == "__main__":
    main()