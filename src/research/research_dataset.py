import asyncio

from src.research.paper_collector import (
    collect_research_papers,
)

from src.research.paper_record import (
    build_research_record,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


TARGET = 1000


async def main():

    print()
    print(
        "========== RESEARCH DATASET BUILD =========="
    )

    print(
        "TARGET:",
        TARGET,
    )

    papers = await collect_research_papers(
        batch_size=100,
        batches_per_query=3,
    )

    print()
    print(
        "UNIQUE PAPERS:",
        len(papers),
    )

    if len(papers) < TARGET:

        raise RuntimeError(
            f"Only {len(papers)} unique papers "
            f"collected. Need at least {TARGET}."
        )

    store = PipelineStore(
        "data/research_papers.jsonl"
    )

    stored = 0
    duplicates = 0
    failed = 0

    for paper in papers:

        try:

            record = build_research_record(
                paper
            )

            result = store.save(
                record
            )

            if result:

                stored += 1

            else:

                duplicates += 1

        except Exception as error:

            failed += 1

            print(
                "RECORD ERROR:",
                error,
            )

    print()
    print(
        "========== DATASET SUMMARY =========="
    )

    print(
        "COLLECTED:",
        len(papers),
    )

    print(
        "STORED:",
        stored,
    )

    print(
        "DUPLICATES:",
        duplicates,
    )

    print(
        "FAILED:",
        failed,
    )

    print(
        "DATABASE COUNT:",
        store.count(),
    )

    if store.count() < TARGET:

        raise RuntimeError(
            "Research dataset contains fewer "
            "than 1,000 records."
        )

    print()
    print(
        "RESEARCH DATASET BUILD: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())