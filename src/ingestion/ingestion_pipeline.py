from dataclasses import dataclass
from datetime import datetime

from src.ingestion.crawler import (
    AsyncCrawler,
)

from src.ingestion.page_parser import (
    PageParser,
    ParsedPage,
)

from src.ingestion.models import (
    SourceConfig,
)

from src.ingestion.freshness_filter import (
    should_accept_record,
)


@dataclass
class IngestionResult:
    source_name: str
    source_type: object
    success: bool
    fresh: bool
    page: ParsedPage | None
    error: str | None


class IngestionPipeline:
    """
    Crawl, parse, and prepare sources for
    LLM processing.
    """

    def __init__(
        self,
        crawler: AsyncCrawler | None = None,
    ):
        self.crawler = (
            crawler
            if crawler is not None
            else AsyncCrawler()
        )

    async def run(
        self,
        sources: list[SourceConfig],
        *,
        now: datetime | None = None,
    ) -> list[IngestionResult]:

        crawl_results = (
            await self.crawler.crawl(
                sources
            )
        )

        results: list[
            IngestionResult
        ] = []

        for crawl_result in crawl_results:

            source = crawl_result.source

            # --------------------------------
            # Crawl failure
            # --------------------------------

            if not crawl_result.success:

                results.append(
                    IngestionResult(
                        source_name=source.name,
                        source_type=source.source_type,
                        success=False,
                        fresh=False,
                        page=None,
                        error=(
                            crawl_result.error
                            or "Crawl failed"
                        ),
                    )
                )

                continue

            # --------------------------------
            # Parse page
            # --------------------------------

            try:

                page = PageParser.parse(
                    crawl_result.content,
                    source.url,
                    now=now,
                )

            except Exception as error:

                results.append(
                    IngestionResult(
                        source_name=source.name,
                        source_type=source.source_type,
                        success=False,
                        fresh=False,
                        page=None,
                        error=str(error),
                    )
                )

                continue

            # --------------------------------
            # Freshness
            # --------------------------------

            fresh = should_accept_record(
                source.source_type,
                page.published_at,
                now=now,
            )

            # --------------------------------
            # Return parsed result
            # --------------------------------

            results.append(
                IngestionResult(
                    source_name=source.name,
                    source_type=source.source_type,
                    success=True,
                    fresh=fresh,
                    page=page,
                    error=None,
                )
            )

        return results