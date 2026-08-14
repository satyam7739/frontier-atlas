import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone

from src.ingestion.feed_fetcher import (
    discover_feed,
)

from src.ingestion.freshness import (
    is_within_24_hours,
)

from src.ingestion.ingestion_pipeline import (
    IngestionPipeline,
)

from src.ingestion.item_extractor import (
    extract_items,
)

from src.ingestion.real_sources import (
    get_signal_sources,
)

from src.llm.pipeline import (
    extract_and_validate,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


@dataclass
class ProcessingSummary:
    sources: int
    successful_sources: int
    failed_sources: int
    total_items: int
    fresh_items: int
    llm_success: int
    stored: int
    duplicates: int
    failed: int
    errors: list


async def main():

    sources = get_signal_sources()

    now = datetime.now(
        timezone.utc
    )

    crawler = IngestionPipeline()

    # --------------------------------
    # Separate storage by signal type
    # --------------------------------

    news_store = PipelineStore(
        "data/news.jsonl"
    )

    jobs_store = PipelineStore(
        "data/jobs.jsonl"
    )

    successful_sources = 0
    failed_sources = 0

    total_items = 0
    fresh_items = 0

    llm_success = 0
    stored = 0
    duplicates = 0
    failed = 0

    errors = []

    print()
    print(
        "========== REAL DATA PIPELINE =========="
    )

    print(
        "TOTAL SOURCES:",
        len(sources),
    )

    # --------------------------------
    # Process each source
    # --------------------------------

    for source in sources:

        # --------------------------------
        # Select destination storage
        # --------------------------------

        if source.source_type.value == "NEWS":

            store = news_store

        elif source.source_type.value == "JOBS":

            store = jobs_store

        else:

            failed_sources += 1
            failed += 1

            errors.append(
                {
                    "source": source.name,
                    "error": (
                        f"Unsupported source type: "
                        f"{source.source_type.value}"
                    ),
                }
            )

            continue

        print()
        print(
            "----------------------------------------"
        )

        print(
            "SOURCE:",
            source.name,
        )

        print(
            "TYPE:",
            source.source_type.value,
        )

        # --------------------------------
        # Crawl
        # --------------------------------

        try:

            crawl_results = await crawler.run(
                [source],
                now=now,
            )

        except Exception as error:

            failed_sources += 1
            failed += 1

            errors.append(
                {
                    "source": source.name,
                    "error": str(error),
                }
            )

            print(
                "CRAWLER ERROR:",
                error,
            )

            continue

        if not crawl_results:

            failed_sources += 1
            failed += 1

            errors.append(
                {
                    "source": source.name,
                    "error": "No crawl result",
                }
            )

            continue

        crawl_result = crawl_results[0]

        if not crawl_result.success:

            failed_sources += 1
            failed += 1

            errors.append(
                {
                    "source": source.name,
                    "error": (
                        crawl_result.error
                        or "Crawl failed"
                    ),
                }
            )

            print(
                "CRAWL FAILED:",
                crawl_result.error,
            )

            continue

        successful_sources += 1

        if crawl_result.page is None:

            failed += 1

            errors.append(
                {
                    "source": source.name,
                    "error": "Page missing",
                }
            )

            continue

        # --------------------------------
        # HTML extraction
        # --------------------------------

        try:

            items = extract_items(
                crawl_result.page.text,
                source.url,
            )

        except Exception as error:

            print(
                "HTML EXTRACTION ERROR:",
                error,
            )

            items = []

        # --------------------------------
        # RSS / Atom fallback
        # --------------------------------

        if not items:

            try:

                feed_result = (
                    await discover_feed(
                        source.url
                    )
                )

            except Exception as error:

                print(
                    "FEED ERROR:",
                    error,
                )

                feed_result = None

            if feed_result is not None:

                items = (
                    feed_result.items
                )

        total_items += len(items)

        print(
            "ITEMS:",
            len(items),
        )

        # --------------------------------
        # Process fresh items
        # --------------------------------

        for item in items:

            if not is_within_24_hours(
                item.published_at,
                now=now,
            ):
                continue

            fresh_items += 1

            print()
            print(
                "FRESH ITEM:",
                item.title,
            )

            print(
                "URL:",
                item.url,
            )

            # --------------------------------
            # LLM extraction
            # --------------------------------

            try:

                result = (
                    await extract_and_validate(
                        item.text,
                        source.name,
                        source_url=item.url,
                    )
                )

            except Exception as error:

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": str(error),
                    }
                )

                print(
                    "LLM ERROR:",
                    error,
                )

                continue

            # --------------------------------
            # LLM failure
            # --------------------------------

            if not result.get(
                "success",
                False,
            ):

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": result.get(
                            "errors",
                            [],
                        ),
                    }
                )

                print(
                    "LLM FAILED:",
                    result.get(
                        "errors",
                        [],
                    ),
                )

                continue

            # --------------------------------
            # Get record
            # --------------------------------

            record = result.get(
                "record"
            )

            if not isinstance(
                record,
                dict,
            ):

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": "Missing LLM record",
                    }
                )

                print(
                    "MISSING LLM RECORD"
                )

                continue

            # --------------------------------
            # Preserve trusted source data
            # --------------------------------

            source_data = record.get(
                "source"
            )

            if not isinstance(
                source_data,
                dict,
            ):

                source_data = {}

                record["source"] = (
                    source_data
                )

            source_data["name"] = (
                source.name
            )

            source_data["url"] = (
                item.url
            )

            # --------------------------------
            # Preserve trusted title
            # --------------------------------

            content_data = record.get(
                "content"
            )

            if not isinstance(
                content_data,
                dict,
            ):

                content_data = {}

                record["content"] = (
                    content_data
                )

            title = (
                item.title.strip()
                if isinstance(
                    item.title,
                    str,
                )
                else ""
            )

            if not title:

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": "Empty item title",
                    }
                )

                print(
                    "EMPTY ITEM TITLE"
                )

                continue

            content_data["title"] = (
                title
            )

            # --------------------------------
            # Preserve schema metadata
            # --------------------------------

            if not record.get(
                "recordId"
            ):

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": "Missing recordId",
                    }
                )

                print(
                    "MISSING RECORD ID"
                )

                continue

            # --------------------------------
            # Duplicate check
            # --------------------------------

            try:

                is_duplicate = (
                    store.contains(
                        record
                    )
                )

            except Exception as error:

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": str(error),
                    }
                )

                print(
                    "DUPLICATE CHECK ERROR:",
                    error,
                )

                continue

            if is_duplicate:

                duplicates += 1

                print(
                    "DUPLICATE: YES"
                )

                continue

            # --------------------------------
            # Save
            # --------------------------------

            try:

                was_stored = store.save(
                    record
                )

            except Exception as error:

                failed += 1

                errors.append(
                    {
                        "source": source.name,
                        "url": item.url,
                        "error": str(error),
                    }
                )

                print(
                    "STORAGE ERROR:",
                    error,
                )

                continue

            if was_stored:

                llm_success += 1
                stored += 1

                print(
                    "LLM SUCCESS: YES"
                )

                print(
                    "STORED: YES"
                )

            else:

                duplicates += 1

                print(
                    "DUPLICATE: YES"
                )

    # --------------------------------
    # Final summary
    # --------------------------------

    summary = ProcessingSummary(
        sources=len(sources),
        successful_sources=successful_sources,
        failed_sources=failed_sources,
        total_items=total_items,
        fresh_items=fresh_items,
        llm_success=llm_success,
        stored=stored,
        duplicates=duplicates,
        failed=failed,
        errors=errors,
    )

    print()
    print(
        "========== FINAL SUMMARY =========="
    )

    print(
        "SOURCES:",
        summary.sources,
    )

    print(
        "SUCCESSFUL SOURCES:",
        summary.successful_sources,
    )

    print(
        "FAILED SOURCES:",
        summary.failed_sources,
    )

    print(
        "TOTAL ITEMS:",
        summary.total_items,
    )

    print(
        "FRESH ITEMS:",
        summary.fresh_items,
    )

    print(
        "LLM SUCCESS:",
        summary.llm_success,
    )

    print(
        "STORED:",
        summary.stored,
    )

    print(
        "DUPLICATES:",
        summary.duplicates,
    )

    print(
        "FAILED:",
        summary.failed,
    )

    print(
        "ERRORS:",
        len(summary.errors),
    )

    print()
    print(
        "REAL DATA PIPELINE COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())