from src.ingestion.models import (
    SourceConfig,
    SourceType,
)


NEWS_SOURCES = [
    SourceConfig(
        name="TechCrunch AI",
        url="https://techcrunch.com/category/artificial-intelligence/",
        source_type=SourceType.NEWS,
    ),
    SourceConfig(
        name="VentureBeat AI",
        url="https://venturebeat.com/category/ai/",
        source_type=SourceType.NEWS,
    ),
    SourceConfig(
        name="The Verge AI",
        url="https://www.theverge.com/ai-artificial-intelligence",
        source_type=SourceType.NEWS,
    ),
    SourceConfig(
        name="MIT Technology Review AI",
        url="https://www.technologyreview.com/topic/artificial-intelligence/",
        source_type=SourceType.NEWS,
    ),
    SourceConfig(
        name="AI News",
        url="https://www.artificialintelligence-news.com/",
        source_type=SourceType.NEWS,
    ),
]


JOB_SOURCES = [
    SourceConfig(
        name="LinkedIn Jobs",
        url="https://www.linkedin.com/jobs/",
        source_type=SourceType.JOBS,
    ),
    SourceConfig(
        name="Indeed",
        url="https://www.indeed.com/",
        source_type=SourceType.JOBS,
    ),
    SourceConfig(
        name="Wellfound",
        url="https://wellfound.com/jobs",
        source_type=SourceType.JOBS,
    ),
    SourceConfig(
        name="Hacker News Jobs",
        url="https://news.ycombinator.com/jobs",
        source_type=SourceType.JOBS,
    ),
    SourceConfig(
        name="AI Jobs",
        url="https://aijobs.net/",
        source_type=SourceType.JOBS,
    ),
]


def get_news_sources() -> list[SourceConfig]:
    return list(NEWS_SOURCES)


def get_job_sources() -> list[SourceConfig]:
    return list(JOB_SOURCES)


def get_signal_sources() -> list[SourceConfig]:
    return (
        get_news_sources()
        + get_job_sources()
    )