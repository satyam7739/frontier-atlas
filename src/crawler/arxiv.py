import aiohttp
import asyncio
import feedparser
import json
from datetime import datetime, timezone

from src.utils.retry import retry_request


ARXIV_URL = "https://export.arxiv.org/api/query"

TOTAL_PAPERS = 1000
BATCH_SIZE = 50


async def get_batch(session, start):

    params = {
        "search_query": "cat:cs.AI",
        "start": start,
        "max_results": BATCH_SIZE,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }

    async def request():

        async with session.get(
            ARXIV_URL,
            params=params,
            timeout=60
        ) as response:

            response.raise_for_status()

            return await response.text()

    xml_data = await retry_request(
        request,
        max_retries=6,
        base_delay=5,
        max_delay=60
    )

    feed = feedparser.parse(
        xml_data
    )

    papers = []

    for paper in feed.entries:

        record = {

            "schemaVersion": "1.0",

            "recordType":
                "RESEARCH_PAPER",

            "source": {
                "name": "arXiv",
                "url": paper.link
            },

            "content": {

                "title":
                    paper.title.strip(),

                "authors": [
                    author.name
                    for author
                    in paper.authors
                ],

                "paper_url":
                    paper.link,

                "github_url":
                    None,

                "github_stars":
                    None,

                "published_date":
                    paper.published
            },

            "collectedAt":
                datetime.now(
                    timezone.utc
                ).isoformat()
        }

        papers.append(record)

    return papers


async def main():

    all_papers = []

    async with aiohttp.ClientSession() as session:

        for start in range(
            0,
            TOTAL_PAPERS,
            BATCH_SIZE
        ):

            try:

                papers = await get_batch(
                    session,
                    start
                )

                all_papers.extend(
                    papers
                )

                print(
                    f"Batch {start}: "
                    f"Collected {len(papers)}"
                )

                print(
                    "Total collected:",
                    len(all_papers)
                )

            except Exception as error:

                print(
                    f"Batch {start} failed:"
                )

                print(error)

                # Continue to the next batch
                continue

            # Polite delay between batches
            await asyncio.sleep(10)


    # Deduplicate by paper URL
    unique_papers = {}

    for paper in all_papers:

        url = paper[
            "content"
        ][
            "paper_url"
        ]

        unique_papers[url] = paper


    final_papers = list(
        unique_papers.values()
    )[:TOTAL_PAPERS]


    with open(
        "data/research_papers.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_papers,
            file,
            indent=2,
            ensure_ascii=False
        )


    print(
        "\n=============================="
    )

    print(
        "COLLECTION COMPLETE"
    )

    print(
        "Unique papers:",
        len(final_papers)
    )

    print(
        "=============================="
    )


if __name__ == "__main__":

    asyncio.run(main())