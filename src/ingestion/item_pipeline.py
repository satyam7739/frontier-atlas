from dataclasses import dataclass
from datetime import datetime

from src.ingestion.item_extractor import (
    ExtractedItem,
    extract_items,
)

from src.ingestion.freshness import (
    is_within_24_hours,
)

from src.llm.pipeline import (
    extract_and_validate,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


@dataclass
class ItemPipelineResult:
    title: str
    url: str
    success: bool
    fresh: bool
    stored: bool
    duplicate: bool
    record: dict | None
    errors: list[str]


async def process_items(
    html: str,
    source_name: str,
    source_url: str,
    store: PipelineStore,
    *,
    now: datetime | None = None,
) -> list[ItemPipelineResult]:
    """
    Extract individual News/Job items, enforce the
    24-hour freshness rule, run LLM extraction,
    validate, and persist unique records.
    """

    if now is None:
        now = datetime.now().astimezone()

    items = extract_items(
        html,
        source_url,
    )

    results: list[
        ItemPipelineResult
    ] = []

    for item in items:

        # --------------------------------
        # Freshness
        # --------------------------------

        if not is_within_24_hours(
            item.published_at,
            now=now,
        ):

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=False,
                    fresh=False,
                    stored=False,
                    duplicate=False,
                    record=None,
                    errors=[
                        "Item is outside "
                        "the 24-hour freshness window"
                    ],
                )
            )

            continue

        # --------------------------------
        # LLM extraction
        # --------------------------------

        try:

            result = await extract_and_validate(
                item.text,
                source_name,
                source_url=item.url,
            )

        except Exception as error:

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=False,
                    fresh=True,
                    stored=False,
                    duplicate=False,
                    record=None,
                    errors=[
                        str(error)
                    ],
                )
            )

            continue

        # --------------------------------
        # LLM failure
        # --------------------------------

        if not result["success"]:

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=False,
                    fresh=True,
                    stored=False,
                    duplicate=False,
                    record=None,
                    errors=[
                        str(error)
                        for error
                        in result.get(
                            "errors",
                            [],
                        )
                    ],
                )
            )

            continue

        record = result.get(
            "record"
        )

        if not isinstance(
            record,
            dict,
        ):

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=False,
                    fresh=True,
                    stored=False,
                    duplicate=False,
                    record=None,
                    errors=[
                        "LLM returned no record"
                    ],
                )
            )

            continue

        # --------------------------------
        # Duplicate protection
        # --------------------------------

        if store.contains(record):

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=True,
                    fresh=True,
                    stored=False,
                    duplicate=True,
                    record=record,
                    errors=[],
                )
            )

            continue

        # --------------------------------
        # Store
        # --------------------------------

        try:

            stored = store.save(
                record
            )

        except Exception as error:

            results.append(
                ItemPipelineResult(
                    title=item.title,
                    url=item.url,
                    success=False,
                    fresh=True,
                    stored=False,
                    duplicate=False,
                    record=record,
                    errors=[
                        str(error)
                    ],
                )
            )

            continue

        results.append(
            ItemPipelineResult(
                title=item.title,
                url=item.url,
                success=True,
                fresh=True,
                stored=stored,
                duplicate=not stored,
                record=record,
                errors=[],
            )
        )

    return results