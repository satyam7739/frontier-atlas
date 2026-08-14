from dataclasses import dataclass


@dataclass
class StartupItem:
    name: str
    website: str | None
    description: str | None
    founders: list[str]
    funding: str | None
    funding_stage: str | None
    location: str | None
    industry: str | None
    founded_year: int | None
    source_url: str


def normalize_startup(
    data: dict,
    source_url: str,
) -> StartupItem:

    founders = data.get(
        "founders",
        [],
    )

    if not isinstance(
        founders,
        list,
    ):
        founders = []

    founded_year = data.get(
        "founded_year"
    )

    if not isinstance(
        founded_year,
        int,
    ):
        founded_year = None

    return StartupItem(
        name=str(
            data.get(
                "name",
                "",
            )
        ).strip(),

        website=data.get(
            "website"
        ),

        description=data.get(
            "description"
        ),

        founders=[
            str(founder).strip()
            for founder in founders
            if str(founder).strip()
        ],

        funding=data.get(
            "funding"
        ),

        funding_stage=data.get(
            "funding_stage"
        ),

        location=data.get(
            "location"
        ),

        industry=data.get(
            "industry"
        ),

        founded_year=founded_year,

        source_url=source_url,
    )