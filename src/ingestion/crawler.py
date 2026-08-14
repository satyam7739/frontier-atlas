import asyncio
from dataclasses import dataclass

from src.ingestion.fetcher import (
    AsyncFetcher,
    FetchError,
)

from src.ingestion.models import (
    SourceConfig,
)


@dataclass
class CrawlResult:
    source: SourceConfig
    success: bool
    content: str | None
    error: str | None


class AsyncCrawler:
    """
    Concurrent crawler for configured sources.
    """

    def __init__(
        self,
        fetcher: AsyncFetcher | None = None,
        max_concurrency: int = 5,
    ):
        if max_concurrency < 1:
            raise ValueError(
                "max_concurrency must be >= 1"
            )

        self.fetcher = (
            fetcher
            if fetcher is not None
            else AsyncFetcher()
        )

        self.semaphore = asyncio.Semaphore(
            max_concurrency
        )

    async def _crawl_one(
        self,
        source: SourceConfig,
    ) -> CrawlResult:

        async with self.semaphore:

            try:

                content = await self.fetcher.fetch(
                    source.url
                )

                return CrawlResult(
                    source=source,
                    success=True,
                    content=content,
                    error=None,
                )

            except FetchError as error:

                return CrawlResult(
                    source=source,
                    success=False,
                    content=None,
                    error=str(error),
                )

            except Exception as error:

                return CrawlResult(
                    source=source,
                    success=False,
                    content=None,
                    error=str(error),
                )

    async def crawl(
        self,
        sources: list[SourceConfig],
    ) -> list[CrawlResult]:
        """
        Crawl enabled sources concurrently.
        """

        enabled_sources = [
            source
            for source in sources
            if source.enabled
        ]

        if not enabled_sources:
            return []

        tasks = [
            self._crawl_one(
                source
            )
            for source in enabled_sources
        ]

        return await asyncio.gather(
            *tasks
        )