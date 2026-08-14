import asyncio
import json
from pathlib import Path

from src.ingestion.fetcher import AsyncFetcher
from src.ingestion.real_sources import get_signal_sources
from src.ingestion.real_signal_pipeline import process_signal_page
from src.storage.pipeline_store import PipelineStore


OUTPUT_DIR = Path("data")


async def process_source(source):
    print(f"\nFetching: {source.name}")
    print(f"URL: {source.url}")

    fetcher = AsyncFetcher(
        timeout=20,
        max_attempts=3,
    )

    try:
        html = await fetcher.fetch(
            source.url
        )
    except Exception as error:
        print(
            f"FETCH FAILED: {source.name}: {error}"
        )
        return {
            "source": source.name,
            "status": "FETCH_FAILED",
            "error": str(error),
        }

    print(
        f"Downloaded {len(html):,} characters"
    )

    output_file = (
        OUTPUT_DIR
        / (
            "news.jsonl"
            if source.source_type.value == "NEWS"
            else "jobs.jsonl"
        )
    )

    store = PipelineStore(
        output_file
    )

    try:
        result = await process_signal_page(
            html,
            source,
            store,
        )

        print(
            f"Items: {result.total_items} | "
            f"Fresh: {result.fresh_items} | "
            f"Stored: {result.stored} | "
            f"Duplicates: {result.duplicates} | "
            f"Failed: {result.failed}"
        )

        return {
            "source": source.name,
            "status": "OK",
            "total": result.total_items,
            "fresh": result.fresh_items,
            "stored": result.stored,
            "duplicates": result.duplicates,
            "failed": result.failed,
        }

    except Exception as error:
        print(
            f"PROCESSING FAILED: "
            f"{source.name}: {error}"
        )

        return {
            "source": source.name,
            "status": "PROCESSING_FAILED",
            "error": str(error),
        }


async def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    sources = get_signal_sources()

    print(
        f"Found {len(sources)} configured sources"
    )

    results = []

    for source in sources:

        result = await process_source(
            source
        )

        results.append(result)

    print("\n========== FINAL SUMMARY ==========")

    for result in results:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())