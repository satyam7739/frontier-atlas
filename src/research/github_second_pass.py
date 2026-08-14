import asyncio
import json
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


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv(
    override=True
)

INPUT_PATH = Path(
    "data/research_papers_enriched.jsonl"
)

OUTPUT_PATH = Path(
    "data/research_papers_enriched_v2.jsonl"
)

MAX_CONCURRENCY = 20

PER_PAPER_TIMEOUT = 45

CHECKPOINT_EVERY = 100


# ============================================================
# LOAD JSONL
# ============================================================

def load_records(
    path: Path,
) -> list[dict]:

    if not path.exists():

        raise FileNotFoundError(
            f"Input file not found: {path}"
        )

    records = []

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:

        for line in file:

            line = line.strip()

            if not line:
                continue

            try:

                record = json.loads(
                    line
                )

            except json.JSONDecodeError:

                continue

            if isinstance(
                record,
                dict,
            ):

                records.append(
                    record
                )

    return records


# ============================================================
# SAVE JSONL
# ============================================================

def save_records(
    path: Path,
    records: list[dict],
) -> None:

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temp_path = path.with_suffix(
        ".tmp"
    )

    with temp_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        for record in records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    temp_path.replace(
        path
    )


# ============================================================
# ENRICH ONE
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

            record["content"] = (
                content
            )

        title = content.get(
            "title",
            "",
        )

        paper_url = content.get(
            "paper_url"
        )

        if not isinstance(
            title,
            str,
        ):

            title = ""

        if not isinstance(
            paper_url,
            str,
        ):

            paper_url = None

        title = title.strip()

        # ----------------------------------------------------
        # Existing verified repository
        # ----------------------------------------------------

        existing_verified = (
            content.get(
                "github_verified"
            )
        )

        existing_url = content.get(
            "github_url"
        )

        if (
            existing_verified is True
            and isinstance(
                existing_url,
                str,
            )
            and existing_url.strip()
        ):

            return (
                record,
                "ALREADY_VERIFIED",
            )

        # ----------------------------------------------------
        # No title
        # ----------------------------------------------------

        if not title:

            return (
                record,
                "NO_TITLE",
            )

        try:

            # =================================================
            # STEP 1
            # Expanded discovery
            # =================================================

            candidate = await asyncio.wait_for(
                discover_github_repository(
                    title,
                    token=token,
                    paper_url=paper_url,
                ),
                timeout=PER_PAPER_TIMEOUT,
            )

            if candidate is None:

                return (
                    record,
                    "NO_REPOSITORY",
                )

            # =================================================
            # STEP 2
            # Verify repository
            # =================================================

            enrichment = await asyncio.wait_for(
                enrich_github_url(
                    candidate.url,
                    token=token,
                ),
                timeout=PER_PAPER_TIMEOUT,
            )

            # =================================================
            # STEP 3
            # Store only verified data
            # =================================================

            content[
                "github_url"
            ] = enrichment.url

            content[
                "github_stars"
            ] = enrichment.stars

            content[
                "github_verified"
            ] = enrichment.verified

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

            return (
                record,
                "TIMEOUT",
            )

        except Exception as error:

            print()
            print(
                "GITHUB SECOND PASS ERROR:"
            )
            print(
                "TITLE:",
                title[:120],
            )
            print(
                "ERROR:",
                error,
            )

            return (
                record,
                "FAILED",
            )


# ============================================================
# MAIN
# ============================================================

async def main():

    print()
    print(
        "========== GITHUB SECOND PASS =========="
    )

    records = load_records(
        INPUT_PATH
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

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

    # --------------------------------------------------------
    # Separate records
    # --------------------------------------------------------

    retry_indices = []

    already_verified = 0

    for index, record in enumerate(
        records
    ):

        content = record.get(
            "content",
            {},
        )

        if not isinstance(
            content,
            dict,
        ):

            retry_indices.append(
                index
            )

            continue

        verified = (
            content.get(
                "github_verified"
            )
            is True
        )

        github_url = content.get(
            "github_url"
        )

        if (
            verified
            and isinstance(
                github_url,
                str,
            )
            and github_url.strip()
        ):

            already_verified += 1

        else:

            retry_indices.append(
                index
            )

    print(
        "ALREADY VERIFIED:",
        already_verified,
    )

    print(
        "SECOND PASS TARGET:",
        len(retry_indices),
    )

    if not retry_indices:

        print()
        print(
            "NOTHING TO RETRY."
        )

        save_records(
            OUTPUT_PATH,
            records,
        )

        return

    # --------------------------------------------------------
    # Concurrency
    # --------------------------------------------------------

    semaphore = asyncio.Semaphore(
        MAX_CONCURRENCY
    )

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    processed = 0

    verified = 0

    found = 0

    no_repo = 0

    timeout = 0

    failed = 0

    start_time = time.monotonic()

    # --------------------------------------------------------
    # Process in batches
    # --------------------------------------------------------

    for start in range(
        0,
        len(retry_indices),
        CHECKPOINT_EVERY,
    ):

        batch_indices = retry_indices[
            start:
            start + CHECKPOINT_EVERY
        ]

        tasks = [
            enrich_one(
                records[index],
                semaphore,
                token,
            )
            for index in batch_indices
        ]

        results = await asyncio.gather(
            *tasks
        )

        for index, result in zip(
            batch_indices,
            results,
        ):

            record, status = result

            records[index] = record

            processed += 1

            if status == "VERIFIED":

                verified += 1

            elif status == "FOUND_NOT_VERIFIED":

                found += 1

            elif status == "NO_REPOSITORY":

                no_repo += 1

            elif status == "TIMEOUT":

                timeout += 1

            elif status == "FAILED":

                failed += 1

        elapsed = (
            time.monotonic()
            - start_time
        )

        rate = (
            processed / elapsed
            if elapsed > 0
            else 0
        )

        print(
            f"PROCESSED: "
            f"{processed}/{len(retry_indices)} | "
            f"VERIFIED: {verified} | "
            f"FOUND: {found} | "
            f"NO REPO: {no_repo} | "
            f"TIMEOUT: {timeout} | "
            f"FAILED: {failed} | "
            f"RATE: {rate:.2f}/sec"
        )

        # ----------------------------------------------------
        # Checkpoint
        # ----------------------------------------------------

        save_records(
            OUTPUT_PATH,
            records,
        )

        print(
            "CHECKPOINT:",
            processed,
            "records saved",
        )

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    final_verified = sum(
        1
        for record in records
        if (
            isinstance(
                record.get(
                    "content",
                    {},
                ),
                dict,
            )
            and record.get(
                "content",
                {},
            ).get(
                "github_verified"
            )
            is True
        )
    )

    print()
    print(
        "========== SECOND PASS COMPLETE =========="
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

    print(
        "PREVIOUS VERIFIED:",
        already_verified,
    )

    print(
        "NEW VERIFIED:",
        verified,
    )

    print(
        "FINAL VERIFIED:",
        final_verified,
    )

    print(
        "OUTPUT:",
        OUTPUT_PATH,
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(
        main()
    )