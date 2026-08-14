from src.ingestion.models import (
    SourceConfig,
    SourceType,
)


RESEARCH_SOURCES = [
    SourceConfig(
        name="arXiv",
        url="https://arxiv.org/",
        source_type=SourceType.RESEARCH,
    ),
    SourceConfig(
        name="Papers With Code",
        url="https://paperswithcode.com/",
        source_type=SourceType.RESEARCH,
    ),
]


NEWS_SOURCES = []

JOB_SOURCES = []

STARTUP_SOURCES = []

PRODUCT_SOURCES = []


ALL_SOURCES = (
    RESEARCH_SOURCES
    + NEWS_SOURCES
    + JOB_SOURCES
    + STARTUP_SOURCES
    + PRODUCT_SOURCES
)