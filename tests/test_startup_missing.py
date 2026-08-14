from src.storage.pipeline_store import (
    PipelineStore,
)


def main():

    store = PipelineStore(
        "data/startups.jsonl"
    )

    records = store.read_all()

    missing_website = []
    missing_description = []
    missing_location = []

    for record in records:

        content = record.get(
            "content",
            {},
        )

        name = content.get(
            "name",
            "UNKNOWN",
        )

        if not content.get(
            "website"
        ):

            missing_website.append(
                name
            )

        if not content.get(
            "description"
        ):

            missing_description.append(
                name
            )

        if not content.get(
            "location"
        ):

            missing_location.append(
                name
            )

    print()
    print(
        "========== STARTUP MISSING DATA =========="
    )

    print(
        "WEBSITE MISSING:",
        len(missing_website),
    )

    print(
        "DESCRIPTION MISSING:",
        len(missing_description),
    )

    print(
        "LOCATION MISSING:",
        len(missing_location),
    )

    print()
    print(
        "----- WEBSITE -----"
    )

    for name in missing_website:

        print(
            name
        )

    print()
    print(
        "----- DESCRIPTION -----"
    )

    for name in missing_description:

        print(
            name
        )

    print()
    print(
        "----- LOCATION -----"
    )

    for name in missing_location:

        print(
            name
        )


if __name__ == "__main__":
    main()