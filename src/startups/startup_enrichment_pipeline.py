import asyncio
import json
from pathlib import Path

from src.startups.startup_enrichment import (
    extract_description,
    fetch_company_page,
    valid_url,
)


INPUT_PATH = Path(
    "data/startups.jsonl"
)

OUTPUT_PATH = Path(
    "data/startups_enriched.jsonl"
)


async def main():

    print()
    print(
        "========== TARGETED STARTUP ENRICHMENT =========="
    )

    if not INPUT_PATH.exists():

        raise FileNotFoundError(
            f"Missing {INPUT_PATH}"
        )

    with INPUT_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    print(
        "INPUT RECORDS:",
        len(records),
    )

    # --------------------------------
    # Find only records missing
    # descriptions AND having a
    # verified website.
    # --------------------------------

    targets = []

    for index, record in enumerate(
        records
    ):

        content = record.get(
            "content",
            {},
        )

        website = content.get(
            "website"
        )

        description = content.get(
            "description"
        )

        if (
            not description
            and valid_url(website)
        ):

            targets.append(
                (
                    index,
                    website,
                )
            )

    print(
        "DESCRIPTION TARGETS:",
        len(targets),
    )

    enriched = 0
    failed = 0

    # --------------------------------
    # Process only targets
    # --------------------------------

    for position, (
        index,
        website,
    ) in enumerate(
        targets,
        start=1,
    ):

        record = records[
            index
        ]

        content = record.get(
            "content",
            {},
        )

        name = content.get(
            "name",
            "UNKNOWN",
        )

        try:

            html = (
                await fetch_company_page(
                    website
                )
            )

            if html:

                description = (
                    extract_description(
                        html
                    )
                )

                if description:

                    content[
                        "description"
                    ] = description

                    record[
                        "content"
                    ] = content

                    enriched += 1

                    print(
                        f"[{position}/"
                        f"{len(targets)}] "
                        f"ENRICHED: {name}"
                    )

                else:

                    print(
                        f"[{position}/"
                        f"{len(targets)}] "
                        f"NO DESCRIPTION: "
                        f"{name}"
                    )

            else:

                failed += 1

                print(
                    f"[{position}/"
                    f"{len(targets)}] "
                    f"FETCH FAILED: "
                    f"{name}"
                )

        except Exception as error:

            failed += 1

            print(
                f"[{position}/"
                f"{len(targets)}] "
                f"ERROR: {name} "
                f"{error}"
            )

        # Small delay only between
        # actual target requests.
        await asyncio.sleep(
            0.2
        )

    # --------------------------------
    # Write complete dataset
    # --------------------------------

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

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

    print()
    print(
        "========== ENRICHMENT SUMMARY =========="
    )

    print(
        "INPUT RECORDS:",
        len(records),
    )

    print(
        "DESCRIPTION TARGETS:",
        len(targets),
    )

    print(
        "NEW DESCRIPTIONS:",
        enriched,
    )

    print(
        "FAILED:",
        failed,
    )

    print(
        "OUTPUT RECORDS:",
        len(records),
    )

    print()
    print(
        "TARGETED STARTUP ENRICHMENT COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())