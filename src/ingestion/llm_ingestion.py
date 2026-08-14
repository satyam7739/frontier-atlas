from dataclasses import dataclass
from datetime import datetime

from src.ingestion.ingestion_pipeline import (
    IngestionPipeline,
)

from src.ingestion.models import (
    SourceConfig,
)

from src.ingestion.freshness_filter import (
    should_accept_record,
)

from src.llm.pipeline import (
    extract_and_validate,
)


@dataclass
class LLMIngestionResult:
    source_name: str
    source_type: str
    success: bool
    fresh: bool
    record: dict | None
    errors: list


class LLMIngestionPipeline:
    """
    Connect crawling, parsing, freshness filtering,
    LLM extraction, and validation.
    """

    def __init__(
        self,
        ingestion: IngestionPipeline | None = None,
    ):
        self.ingestion = (
            ingestion
            if ingestion is not None
            else IngestionPipeline()
        )

    async def run(
        self,
        sources: list[SourceConfig],
        *,
        now: datetime | None = None,
    ) -> list[LLMIngestionResult]:

        ingestion_results = (
            await self.ingestion.run(
                sources,
                now=now,
            )
        )

        results: list[
            LLMIngestionResult
        ] = []

        for item in ingestion_results:

            source_name = item.source_name
            source_type = item.source_type

            # --------------------------------
            # Crawl / parse failure
            # --------------------------------

            if not item.success:

                results.append(
                    LLMIngestionResult(
                        source_name=source_name,
                        source_type=source_type.value,
                        success=False,
                        fresh=False,
                        record=None,
                        errors=[
                            item.error
                            or "Ingestion failed"
                        ],
                    )
                )

                continue

            # --------------------------------
            # Parsed page check
            # --------------------------------

            if item.page is None:

                results.append(
                    LLMIngestionResult(
                        source_name=source_name,
                        source_type=source_type.value,
                        success=False,
                        fresh=False,
                        record=None,
                        errors=[
                            "Parsed page is missing"
                        ],
                    )
                )

                continue

            # --------------------------------
            # Freshness check
            # --------------------------------

            fresh = should_accept_record(
                source_type,
                item.page.published_at,
                now=now,
            )

            if not fresh:

                results.append(
                    LLMIngestionResult(
                        source_name=source_name,
                        source_type=source_type.value,
                        success=False,
                        fresh=False,
                        record=None,
                        errors=[
                            "Record is outside "
                            "the freshness window"
                        ],
                    )
                )

                continue

            # --------------------------------
            # LLM extraction
            # --------------------------------

            try:

                result = await extract_and_validate(
                    item.page.text,
                    source_name,
                    source_url=item.page.url,
                )

            except Exception as error:

                results.append(
                    LLMIngestionResult(
                        source_name=source_name,
                        source_type=source_type.value,
                        success=False,
                        fresh=True,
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
                    LLMIngestionResult(
                        source_name=source_name,
                        source_type=source_type.value,
                        success=False,
                        fresh=True,
                        record=None,
                        errors=result.get(
                            "errors",
                            [],
                        ),
                    )
                )

                continue

            # --------------------------------
            # Successful extraction
            # --------------------------------

            results.append(
                LLMIngestionResult(
                    source_name=source_name,
                    source_type=source_type.value,
                    success=True,
                    fresh=True,
                    record=result["record"],
                    errors=[],
                )
            )

        return results