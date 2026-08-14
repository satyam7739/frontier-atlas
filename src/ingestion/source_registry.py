from dataclasses import dataclass

from src.ingestion.models import SourceType


@dataclass(frozen=True)
class RealSource:
    name: str
    url: str
    source_type: SourceType


NEWS_SOURCES = [
    RealSource(
        name="TechCrunch AI",
        url="https://techcrunch.com/category/artificial-intelligence/",
        source_type=SourceType.NEWS,
    ),
    RealSource(
        name="VentureBeat AI",
        url="https://venturebeat.com/category/ai/",
        source_type=SourceType.NEWS,
    ),
    RealSource(
        name="The Verge AI",
        url="https://www.theverge.com/ai-artificial-intelligence",
        source_type=SourceType.NEWS,
    ),
    RealSource(
        name="MIT Technology Review AI",
        url="https://www.technologyreview.com/topic/artificial-intelligence/",
        source_type=SourceType.NEWS,
    ),
    RealSource(
        name="AI News",
        url="https://www.artificialintelligence-news.com/",
        source_type=SourceType.NEWS,
    ),
]


JOB_SOURCES = [
    RealSource(
        name="LinkedIn AI Jobs",
        url="https://www.linkedin.com/jobs/",
        source_type=SourceType.JOBS,
    ),
    RealSource(
        name="Indeed AI Jobs",
        url="https://www.indeed.com/",
        source_type=SourceType.JOBS,
    ),
    RealSource(
        name="Wellfound AI Jobs",
        url="https://wellfound.com/jobs",
        source_type=SourceType.JOBS,
    ),
    RealSource(
        name="Hacker News Jobs",
        url="https://news.ycombinator.com/jobs",
        source_type=SourceType.JOBS,
    ),
    RealSource(
        name="AI Jobs",
        url="https://aijobs.net/",
        source_type=SourceType.JOBS,
    ),
]


def get_real_news_sources() -> list[RealSource]:
    return list(NEWS_SOURCES)


def get_real_job_sources() -> list[RealSource]:
    return list(JOB_SOURCES)