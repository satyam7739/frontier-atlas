import asyncio
import os
import time
from pathlib import Path

from dotenv import load_dotenv

from src.research.github_discovery import (
    discover_github_repository,
)

from src.research.github_enrichment import (
    enrich_github_url,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv(
    override=True
)

INPUT_PATH = Path(
    "data/research_papers.jsonl"
)

OUTPUT_PATH = Path(
    "data/research_papers_enriched.jsonl"
)

# Maximum simultaneous GitHub operations.
#
# 20 is deliberately bounded so that the pipeline
# remains reliable instead of flooding the GitHub API.
MAX_CONCURRENCY = 20

# Maximum time allowed for one paper.
PER_PAPER_TIMEOUT = 45

# Show progress every N completed records.
PROGRESS_INTERVAL = 25

# Save a durable checkpoint every N records.
CHECKPOINT_INTERVAL = 100


# ============================================================
# SINGLE PAPER ENRICHMENT
# ============================================================

async def enrich_one(
    record: dict,
    semaphore: asyncio.Semaphore,
    token: str | None,
) -> tuple[dict, str]:

    async with semaphore:

        content = record.get(
            "content",
            {},
        )

        if not isinstance(
            content,
            dict,
        ):

            content = {}

            record["content"] = content

        title = content.get(
            "title",
            "",
        )

        if not isinstance(
            title,
            str,
        ):

            title = ""

        title = title.strip()

        # ----------------------------------------------------
        # No title
        # ----------------------------------------------------

        if not title:

            content["github_url"] = None
            content["github_stars"] = None
            content["github_verified"] = False

            return (
                record,
                "NO_TITLE",
            )

        try:

            # =================================================
            # STEP 1
            # Existing GitHub URL
            # =================================================

            github_url = content.get(
                "github_url"
            )

            if isinstance(
                github_url,
                str,
            ):

                github_url = github_url.strip()

            else:

                github_url = None

            # =================================================
            # STEP 2
            # Discover repository
            # =================================================

            if not github_url:

                candidate = await asyncio.wait_for(
                    discover_github_repository(
                        title,
                        token=token,
                    ),
                    timeout=PER_PAPER_TIMEOUT,
                )

                if candidate is None:

                    content["github_url"] = None
                    content["github_stars"] = None
                    content["github_verified"] = False

                    return (
                        record,
                        "NO_REPOSITORY",
                    )

                github_url = candidate.url

            # =================================================
            # STEP 3
            # Verify repository
            # =================================================

            enrichment = await asyncio.wait_for(
                enrich_github_url(
                    github_url,
                    token=token,
                ),
                timeout=PER_PAPER_TIMEOUT,
            )

            # =================================================
            # STEP 4
            # Store metadata
            # =================================================

            content["github_url"] = (
                enrichment.url
            )

            content["github_stars"] = (
                enrichment.stars
            )

            content["github_verified"] = (
                enrichment.verified
            )

            # =================================================
            # STEP 5
            # Classification
            # =================================================

            if enrichment.verified:

                return (
                    record,
                    "VERIFIED",
                )

            if enrichment.repository:

                return (
                    record,
                    "FOUND_NOT_VERIFIED",
                )

            return (
                record,
                "NO_REPOSITORY",
            )

        except asyncio.TimeoutError:

            content["github_url"] = None
            content["github_stars"] = None
            content["github_verified"] = False

            return (
                record,
                "TIMEOUT",
            )

        except Exception as error:

            print()
            print(
                "GITHUB ERROR:",
                title[:100],
            )

            print(
                "ERROR:",
                repr(error),
            )

            content["github_url"] = None
            content["github_stars"] = None
            content["github_verified"] = False

            return (
                record,
                "FAILED",
            )


# ============================================================
# MAIN
# ============================================================

async def main():

    start_time = time.perf_counter()

    # --------------------------------------------------------
    # Load records
    # --------------------------------------------------------

    source_store = PipelineStore(
        INPUT_PATH
    )

    raw_records = (
        source_store.read_all()
    )

    print()
    print(
        "========== GITHUB RESEARCH ENRICHMENT =========="
    )

    print(
        "RAW PAPERS:",
        len(raw_records),
    )

    # --------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------

    unique_records = []

    seen = set()

    for record in raw_records:

        content = record.get(
            "content",
            {},
        )

        if isinstance(
            content,
            dict,
        ):

            paper_url = content.get(
                "paper_url"
            )

        else:

            paper_url = None

        key = (
            paper_url
            or record.get(
                "recordId"
            )
        )

        if not key:
            continue

        if key in seen:
            continue

        seen.add(key)

        unique_records.append(
            record
        )

    print(
        "UNIQUE PAPERS:",
        len(unique_records),
    )

    # --------------------------------------------------------
    # GitHub authentication
    # --------------------------------------------------------

    token = os.getenv(
        "GITHUB_TOKEN"
    )

    if token:

        print(
            "GITHUB AUTH:",
            "TOKEN CONFIGURED",
        )

    else:

        print(
            "GITHUB AUTH:",
            "NO TOKEN",
        )

    print(
        "MAX CONCURRENCY:",
        MAX_CONCURRENCY,
    )

    # --------------------------------------------------------
    # Output store
    # --------------------------------------------------------

    if OUTPUT_PATH.exists():

        OUTPUT_PATH.unlink()

    output_store = PipelineStore(
        OUTPUT_PATH
    )

    # --------------------------------------------------------
    # Semaphore
    # --------------------------------------------------------

    semaphore = asyncio.Semaphore(
        MAX_CONCURRENCY
    )

    # --------------------------------------------------------
    # Create tasks
    #
    # Tasks are cheap. The semaphore ensures that only
    # MAX_CONCURRENCY GitHub operations execute simultaneously.
    # --------------------------------------------------------

    tasks = []

    for record in unique_records:

        tasks.append(
            asyncio.create_task(
                enrich_one(
                    record,
                    semaphore,
                    token,
                )
            )
        )

    # --------------------------------------------------------
    # Counters
    # --------------------------------------------------------

    verified = 0
    found = 0
    no_repository = 0
    timeout = 0
    failed = 0
    no_title = 0

    processed = 0
    total = len(tasks)

    # --------------------------------------------------------
    # Process results as soon as they finish
    # --------------------------------------------------------

    for future in asyncio.as_completed(
        tasks
    ):

        try:

            result = await future

        except Exception as error:

            processed += 1
            failed += 1

            print()
            print(
                "TASK ERROR:",
                repr(error),
            )

            continue

        record, status = result

        processed += 1

        # ----------------------------------------------------
        # Save record immediately
        # ----------------------------------------------------

        output_store.save(
            record
        )

        # ----------------------------------------------------
        # Counters
        # ----------------------------------------------------

        if status == "VERIFIED":

            verified += 1

        elif status == "FOUND_NOT_VERIFIED":

            found += 1

        elif status == "NO_REPOSITORY":

            no_repository += 1

        elif status == "TIMEOUT":

            timeout += 1

        elif status == "FAILED":

            failed += 1

        elif status == "NO_TITLE":

            no_title += 1

        # ----------------------------------------------------
        # Live progress
        # ----------------------------------------------------

        if (
            processed % PROGRESS_INTERVAL == 0
            or processed == total
        ):

            elapsed = (
                time.perf_counter()
                - start_time
            )

            rate = (
                processed / elapsed
                if elapsed > 0
                else 0
            )

            print(
                f"PROCESSED: "
                f"{processed}/{total} "
                f"| VERIFIED: {verified} "
                f"| FOUND: {found} "
                f"| NO REPO: {no_repository} "
                f"| TIMEOUT: {timeout} "
                f"| FAILED: {failed} "
                f"| RATE: {rate:.2f}/sec"
            )

        # ----------------------------------------------------
        # Checkpoint
        # ----------------------------------------------------

        if (
            processed % CHECKPOINT_INTERVAL == 0
            or processed == total
        ):

            print(
                "CHECKPOINT:",
                processed,
                "records saved",
            )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    elapsed = (
        time.perf_counter()
        - start_time
    )

    print()
    print(
        "========== GITHUB ENRICHMENT COMPLETE =========="
    )

    print(
        "RAW PAPERS:",
        len(raw_records),
    )

    print(
        "UNIQUE PAPERS:",
        len(unique_records),
    )

    print(
        "PROCESSED:",
        processed,
    )

    print(
        "VERIFIED:",
        verified,
    )

    print(
        "FOUND NOT VERIFIED:",
        found,
    )

    print(
        "NO REPOSITORY:",
        no_repository,
    )

    print(
        "NO TITLE:",
        no_title,
    )

    print(
        "TIMEOUT:",
        timeout,
    )

    print(
        "FAILED:",
        failed,
    )

    print(
        "OUTPUT:",
        OUTPUT_PATH,
    )

    print(
        "ELAPSED:",
        f"{elapsed:.2f}s",
    )

    if elapsed > 0:

        print(
            "RATE:",
            f"{processed / elapsed:.2f} papers/sec",
        )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(
        main()
    )