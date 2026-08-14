from dataclasses import dataclass
from datetime import datetime, timezone

from src.ingestion.item_extractor import (
    extract_items,
)

from src.ingestion.freshness import (
    is_within_24_hours,
)

from src.ingestion.models import (
    SourceConfig,
)

from src.llm.pipeline import (
    extract_and_validate,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


@dataclass
class SignalResult:
    source_name: str
    source_type: str
    total_items: int
    fresh_items: int
    stored: int
    duplicates: int
    failed: int
    errors: list


async def process_signal_page(
    html: str,
    source: SourceConfig,
    store: PipelineStore,
    *,
    now: datetime | None = None,
) -> SignalResult:
    """
    Process a real News/Jobs listing page.

    Flow:

        HTML
          ↓
        individual items
          ↓
        24-hour freshness
          ↓
        LLM extraction
          ↓
        validation
          ↓
        duplicate protection
          ↓
        storage
    """

    if now is None:
        now = datetime.now(
            timezone.utc
        )

    # --------------------------------
    # Extract individual items
    # --------------------------------

    items = extract_items(
        html,
        source.url,
    )

    total_items = len(items)
    fresh_items = 0
    stored = 0
    duplicates = 0
    failed = 0

    errors = []

    # --------------------------------
    # Process each item
    # --------------------------------

    for item in items:

        # --------------------------------
        # Freshness
        # --------------------------------

        if not is_within_24_hours(
            item.published_at,
            now=now,
        ):
            continue

        fresh_items += 1

        # --------------------------------
        # LLM extraction
        # --------------------------------

        try:

            result = await extract_and_validate(
                item.text,
                source.name,
                source_url=item.url,
            )

        except Exception as error:

            failed += 1

            errors.append(
                {
                    "url": item.url,
                    "error": str(error),
                }
            )

            continue

        # --------------------------------
        # LLM failure
        # --------------------------------

        if not result["success"]:

            failed += 1

            errors.append(
                {
                    "url": item.url,
                    "error": result.get(
                        "errors",
                        [],
                    ),
                }
            )

            continue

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
                    "url": item.url,
                    "error": (
                        "Missing validated record"
                    ),
                }
            )

            continue

        # --------------------------------
        # Make sure actual article URL
        # is used as the source URL.
        #
        # This prevents the LLM from
        # replacing the traceable source.
        # --------------------------------

        source_data = record.get(
            "source"
        )

        if not isinstance(
            source_data,
            dict,
        ):

            failed += 1

            errors.append(
                {
                    "url": item.url,
                    "error": (
                        "Record source is invalid"
                    ),
                }
            )

            continue

        source_data["url"] = item.url

        # --------------------------------
        # Duplicate check
        # --------------------------------

        if store.contains(
            record
        ):

            duplicates += 1

            continue

        # --------------------------------
        # Persist
        # --------------------------------

        try:

            was_stored = store.save(
                record
            )

        except Exception as error:

            failed += 1

            errors.append(
                {
                    "url": item.url,
                    "error": str(error),
                }
            )

            continue

        if was_stored:

            stored += 1

        else:

            duplicates += 1

    return SignalResult(
        source_name=source.name,
        source_type=(
            source.source_type.value
        ),
        total_items=total_items,
        fresh_items=fresh_items,
        stored=stored,
        duplicates=duplicates,
        failed=failed,
        errors=errors,
    )