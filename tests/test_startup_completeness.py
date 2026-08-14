from collections import Counter

from src.storage.pipeline_store import (
    PipelineStore,
)


def main():

    store = PipelineStore(
        "data/startups.jsonl"
    )

    records = store.read_all()

    print()
    print(
        "========== STARTUP COMPLETENESS AUDIT =========="
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

    missing = Counter()

    for record in records:

        content = record.get(
            "content",
            {},
        )

        if not content.get(
            "name"
        ):
            missing["name"] += 1

        if not content.get(
            "website"
        ):
            missing["website"] += 1

        if not content.get(
            "description"
        ):
            missing["description"] += 1

        founders = content.get(
            "founders"
        )

        if not founders:
            missing["founders"] += 1

        if not content.get(
            "funding"
        ):
            missing["funding"] += 1

        if not content.get(
            "funding_stage"
        ):
            missing["funding_stage"] += 1

        if not content.get(
            "location"
        ):
            missing["location"] += 1

        if not content.get(
            "industry"
        ):
            missing["industry"] += 1

        if content.get(
            "founded_year"
        ) is None:
            missing["founded_year"] += 1

    print()
    print(
        "========== MISSING FIELDS =========="
    )

    for field in (
        "name",
        "website",
        "description",
        "founders",
        "funding",
        "funding_stage",
        "location",
        "industry",
        "founded_year",
    ):

        print(
            f"{field}:",
            missing[field],
        )

    print()
    print(
        "STARTUP COMPLETENESS AUDIT COMPLETE"
    )


if __name__ == "__main__":
    main()