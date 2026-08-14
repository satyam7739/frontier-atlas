import asyncio

from src.research.paper_deduplicator import (
    deduplicate_papers,
)

from src.research.paper_fetcher import (
    fetch_papers,
)


ARXIV_QUERIES = [
    "cat:cs.AI",
    "cat:cs.LG",
    "cat:cs.CL",
    "cat:cs.CV",
    "cat:cs.RO",
]


async def collect_research_papers(
    *,
    batch_size: int = 100,
    batches_per_query: int = 3,
) -> list:

    all_papers = []

    for query in ARXIV_QUERIES:

        for batch in range(
            batches_per_query
        ):

            start = (
                batch * batch_size
            )

            url = (
                "https://export.arxiv.org/api/"
                "query?"
                f"search_query={query}"
                f"&start={start}"
                f"&max_results={batch_size}"
                "&sortBy=submittedDate"
                "&sortOrder=descending"
            )

            print()
            print(
                "QUERY:",
                query,
            )

            print(
                "BATCH:",
                batch + 1,
            )

            try:

                papers = await fetch_papers(
                    url
                )

            except Exception as error:

                print(
                    "FETCH ERROR:",
                    error,
                )

                continue

            print(
                "FETCHED:",
                len(papers),
            )

            all_papers.extend(
                papers
            )

            # Be polite to arXiv.
            await asyncio.sleep(
                3
            )

    unique_papers = (
        deduplicate_papers(
            all_papers
        )
    )

    return unique_papers