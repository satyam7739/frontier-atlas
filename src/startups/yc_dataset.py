import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from src.startups.startup_fetcher import (
    normalize_startup,
)

from src.startups.yc_api import (
    fetch_yc_companies,
)


OUTPUT_PATH = Path(
    "data/startups.jsonl"
)


def normalize_url(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    value = value.strip()

    if not value:
        return None

    if not value.startswith(
        (
            "http://",
            "https://",
        )
    ):
        value = (
            "https://"
            + value
        )

    try:
        parsed = urlparse(
            value
        )

    except ValueError:
        return None

    if not parsed.netloc:
        return None

    return value


def get_industry(
    company: dict,
) -> str | None:

    industry = company.get(
        "industry"
    )

    if isinstance(
        industry,
        str,
    ) and industry.strip():

        return industry.strip()

    industries = company.get(
        "industries"
    )

    if isinstance(
        industries,
        list,
    ):

        for value in industries:

            if isinstance(
                value,
                str,
            ) and value.strip():

                return value.strip()

    return None


def build_record(
    company: dict,
) -> dict:

    website = normalize_url(
        company.get(
            "website"
        )
    )

    description = (
        company.get(
            "long_description"
        )
        or company.get(
            "one_liner"
        )
        or company.get(
            "short_description"
        )
    )

    location = company.get(
        "all_locations"
    )

    if not isinstance(
        location,
        str,
    ):
        location = company.get(
            "location"
        )

    if not isinstance(
        location,
        str,
    ):
        location = None

    # YC does not provide a reliable
    # dedicated founders field in the
    # source schema we are using.
    founders = []

    # Do not invent funding values.
    funding = None

    # YC's "stage" is the closest
    # source-provided stage field.
    funding_stage = company.get(
        "stage"
    )

    # Do not convert launched_at
    # into founded_year.
    founded_year = None

    startup = normalize_startup(
        {
            "name": company.get(
                "name"
            ),

            "website": website,

            "description": description,

            "founders": founders,

            "funding": funding,

            "funding_stage": (
                funding_stage
            ),

            "location": location,

            "industry": get_industry(
                company
            ),

            "founded_year": founded_year,
        },
        "https://www.ycombinator.com/companies",
    )

    if not startup.name:
        raise ValueError(
            "Startup name is missing"
        )

    # --------------------------------
    # Stable record ID
    # --------------------------------

    company_id = company.get(
        "id"
    )

    if company_id is not None:

        record_id = (
            f"startup:yc:{company_id}"
        )

    else:

        slug = company.get(
            "slug"
        )

        if isinstance(
            slug,
            str,
        ) and slug.strip():

            record_id = (
                "startup:yc:"
                + slug.strip()
                .lower()
            )

        else:

            record_id = (
                "startup:"
                + startup.name
                .lower()
                .strip()
                .replace(
                    " ",
                    "-"
                )
            )

    # --------------------------------
    # Record
    # --------------------------------

    return {
        "recordId": record_id,

        "schemaVersion": "1.0",

        "recordType": "STARTUP",

        "source": {
            "name": "Y Combinator",
            "url": (
                "https://www.ycombinator.com/"
                "companies"
            ),
        },

        "content": {
            "name": startup.name,

            "website": startup.website,

            "description": (
                startup.description
            ),

            "founders": (
                startup.founders
            ),

            "funding": (
                startup.funding
            ),

            "funding_stage": (
                startup.funding_stage
            ),

            "location": (
                startup.location
            ),

            "industry": (
                startup.industry
            ),

            "founded_year": (
                startup.founded_year
            ),

            # Additional YC source fields
            # are preserved when available.

            "yc_batch": company.get(
                "batch"
            ),

            "yc_stage": company.get(
                "stage"
            ),

            "yc_industries": (
                company.get(
                    "industries",
                    []
                )
            ),

            "yc_tags": (
                company.get(
                    "tags",
                    []
                )
            ),

            "yc_company_url": (
                company.get(
                    "url"
                )
            ),
        },

        "processing": {
            "status": "VALIDATED",
        },

        "collectedAt": (
            datetime.now(
                timezone.utc
            ).isoformat()
        ),
    }


async def main():

    print()
    print(
        "========== YC STARTUP DATASET =========="
    )

    # --------------------------------
    # Fetch real YC data
    # --------------------------------

    companies = (
        await fetch_yc_companies()
    )

    print(
        "RAW COMPANIES:",
        len(companies),
    )

    # --------------------------------
    # Prepare output
    # --------------------------------

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if OUTPUT_PATH.exists():
        OUTPUT_PATH.unlink()

    seen_ids = set()
    seen_names = set()

    records = []

    duplicates = 0
    failed = 0

    # --------------------------------
    # Build records
    # --------------------------------

    for index, company in enumerate(
        companies,
        start=1,
    ):

        try:

            record = build_record(
                company
            )

            record_id = record.get(
                "recordId"
            )

            name = (
                record[
                    "content"
                ][
                    "name"
                ]
                .strip()
                .lower()
            )

            # ----------------------------
            # Duplicate ID
            # ----------------------------

            if record_id in seen_ids:

                duplicates += 1
                continue

            # ----------------------------
            # Duplicate name
            # ----------------------------

            if name in seen_names:

                duplicates += 1
                continue

            seen_ids.add(
                record_id
            )

            seen_names.add(
                name
            )

            records.append(
                record
            )

        except Exception as error:

            failed += 1

            print(
                "FAILED:",
                index,
                error,
            )

        # Progress
        if (
            index % 1000 == 0
            or index == len(companies)
        ):

            print(
                "PROCESSED:",
                index,
                "/",
                len(companies),
            )

    # --------------------------------
    # Bulk JSONL write
    # --------------------------------

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        for record in records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    stored = len(records)

    # --------------------------------
    # Summary
    # --------------------------------

    print()
    print(
        "========== STARTUP DATASET SUMMARY =========="
    )

    print(
        "RAW:",
        len(companies),
    )

    print(
        "STORED:",
        stored,
    )

    print(
        "DUPLICATES:",
        duplicates,
    )

    print(
        "FAILED:",
        failed,
    )

    print(
        "DATABASE COUNT:",
        stored,
    )

    print()

    if stored >= 1000:

        print(
            "STARTUP DATASET BUILD: PASS"
        )

    else:

        raise AssertionError(
            "Fewer than 1,000 startup records"
        )


if __name__ == "__main__":
    asyncio.run(main())