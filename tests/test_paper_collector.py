import asyncio

from src.research.paper_collector import (
    collect_research_papers,
)


async def main():

    print()
    print(
        "========== RESEARCH PAPER COLLECTION =========="
    )

    papers = (
        await collect_research_papers(
            batch_size=100,
            batches_per_query=1,
        )
    )

    print()
    print(
        "UNIQUE PAPERS:",
        len(papers),
    )

    assert len(papers) > 0

    print()
    print(
        "RESEARCH PAPER COLLECTION: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())