import asyncio

from src.research.paper_sources import (
    RESEARCH_SOURCES,
)

from src.research.paper_fetcher import (
    fetch_papers,
)


async def main():

    source = RESEARCH_SOURCES[0]

    print()
    print(
        "========== RESEARCH PAPER FETCH =========="
    )

    print(
        "SOURCE:",
        source.name,
    )

    papers = await fetch_papers(
        source.url
    )

    print(
        "PAPERS:",
        len(papers),
    )

    assert len(papers) > 0

    for paper in papers[:3]:

        print()
        print(
            "TITLE:",
            paper.title,
        )

        print(
            "AUTHORS:",
            paper.authors,
        )

        print(
            "URL:",
            paper.paper_url,
        )

        print(
            "PUBLISHED:",
            paper.published_date,
        )

    print()
    print(
        "RESEARCH PAPER FETCH: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())