from typing import Iterable

from src.storage.pipeline_store import (
    PipelineStore,
)

from src.storage.record_processor import (
    process_record,
)

from src.utils.logger import get_logger


logger = get_logger(
    "frontier.batch"
)


async def process_batch(
    sources: Iterable[dict],
    store: PipelineStore,
) -> dict:
    """
    Process multiple sources safely.

    Already stored records are skipped by
    process_record().
    """

    total = 0
    successful = 0
    stored = 0
    duplicates = 0
    failed = 0

    errors = []

    for source in sources:

        total += 1

        content = source.get(
            "content"
        )

        source_name = source.get(
            "source_name"
        )

        # -----------------------------
        # Validate input
        # -----------------------------

        if not isinstance(
            content,
            str,
        ) or not content.strip():

            failed += 1

            errors.append(
                {
                    "source": source_name,
                    "error": (
                        "Missing or empty content"
                    ),
                }
            )

            logger.error(
                "Empty content: %s",
                source_name,
            )

            continue

        if not isinstance(
            source_name,
            str,
        ) or not source_name.strip():

            failed += 1

            errors.append(
                {
                    "source": source_name,
                    "error": (
                        "Missing source name"
                    ),
                }
            )

            logger.error(
                "Missing source name"
            )

            continue

        # -----------------------------
        # Process source
        # -----------------------------

        try:

            result = await process_record(
                content,
                source_name,
                store,
            )

        except Exception as error:

            failed += 1

            errors.append(
                {
                    "source": source_name,
                    "error": str(error),
                }
            )

            logger.exception(
                "Unexpected error: %s",
                source_name,
            )

            continue

        # -----------------------------
        # Handle failure
        # -----------------------------

        if not result["success"]:

            failed += 1

            errors.append(
                {
                    "source": source_name,
                    "error": result["errors"],
                }
            )

            continue

        successful += 1

        # -----------------------------
        # Handle duplicate
        # -----------------------------

        if result["duplicate"]:

            duplicates += 1

            logger.info(
                "Duplicate skipped: %s",
                source_name,
            )

            continue

        # -----------------------------
        # Handle stored record
        # -----------------------------

        if result["stored"]:

            stored += 1

            logger.info(
                "Stored: %s",
                source_name,
            )

    return {
        "total": total,
        "successful": successful,
        "stored": stored,
        "duplicates": duplicates,
        "failed": failed,
        "errors": errors,
    }