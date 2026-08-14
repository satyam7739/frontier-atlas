from dataclasses import dataclass

from src.ingestion.models import SourceType


@dataclass(frozen=True)
class IngestionRule:
    source_type: SourceType
    require_published_date: bool
    freshness_hours: int | None
    require_github: bool


RULES = {
    SourceType.STARTUPS: IngestionRule(
        source_type=SourceType.STARTUPS,
        require_published_date=False,
        freshness_hours=None,
        require_github=False,
    ),

    SourceType.PRODUCTS: IngestionRule(
        source_type=SourceType.PRODUCTS,
        require_published_date=False,
        freshness_hours=None,
        require_github=False,
    ),

    SourceType.RESEARCH: IngestionRule(
        source_type=SourceType.RESEARCH,
        require_published_date=True,
        freshness_hours=None,
        require_github=True,
    ),

    SourceType.JOBS: IngestionRule(
        source_type=SourceType.JOBS,
        require_published_date=True,
        freshness_hours=24,
        require_github=False,
    ),

    SourceType.NEWS: IngestionRule(
        source_type=SourceType.NEWS,
        require_published_date=True,
        freshness_hours=24,
        require_github=False,
    ),
}


def get_rule(
    source_type: SourceType,
) -> IngestionRule:

    if not isinstance(
        source_type,
        SourceType,
    ):
        raise ValueError(
            "Invalid source type"
        )

    return RULES[source_type]