from urllib.parse import urlparse

from src.storage.pipeline_store import (
    PipelineStore,
)


def valid_url(
    value: str | None,
) -> bool:

    if not isinstance(
        value,
        str,
    ):
        return False

    value = value.strip()

    if not value:
        return False

    try:
        parsed = urlparse(
            value
        )
    except ValueError:
        return False

    return (
        parsed.scheme
        in ("http", "https")
        and bool(parsed.netloc)
    )


def main():

    store = PipelineStore(
        "data/startups.jsonl"
    )

    records = store.read_all()

    print()
    print(
        "========== STARTUP DATASET AUDIT =========="
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

    passed = 0
    failed = 0
    errors = []

    seen_ids = set()
    seen_names = set()

    for index, record in enumerate(
        records,
        start=1,
    ):

        record_errors = []

        # --------------------------------
        # Object
        # --------------------------------

        if not isinstance(
            record,
            dict,
        ):

            record_errors.append(
                "Record must be an object"
            )

        else:

            # --------------------------------
            # Record ID
            # --------------------------------

            record_id = record.get(
                "recordId"
            )

            if not isinstance(
                record_id,
                str,
            ) or not record_id.strip():

                record_errors.append(
                    "Missing recordId"
                )

            elif record_id in seen_ids:

                record_errors.append(
                    "Duplicate recordId"
                )

            else:

                seen_ids.add(
                    record_id
                )

            # --------------------------------
            # Schema
            # --------------------------------

            if (
                record.get(
                    "schemaVersion"
                )
                != "1.0"
            ):

                record_errors.append(
                    "Invalid schemaVersion"
                )

            # --------------------------------
            # Type
            # --------------------------------

            if (
                record.get(
                    "recordType"
                )
                != "STARTUP"
            ):

                record_errors.append(
                    "Invalid recordType"
                )

            # --------------------------------
            # Source
            # --------------------------------

            source = record.get(
                "source"
            )

            if not isinstance(
                source,
                dict,
            ):

                record_errors.append(
                    "Invalid source"
                )

            else:

                if (
                    source.get("name")
                    != "Y Combinator"
                ):

                    record_errors.append(
                        "Invalid source.name"
                    )

                if not valid_url(
                    source.get("url")
                ):

                    record_errors.append(
                        "Invalid source.url"
                    )

            # --------------------------------
            # Content
            # --------------------------------

            content = record.get(
                "content"
            )

            if not isinstance(
                content,
                dict,
            ):

                record_errors.append(
                    "Invalid content"
                )

            else:

                name = content.get(
                    "name"
                )

                if not isinstance(
                    name,
                    str,
                ) or not name.strip():

                    record_errors.append(
                        "Missing content.name"
                    )

                else:

                    normalized_name = (
                        name.strip().lower()
                    )

                    if (
                        normalized_name
                        in seen_names
                    ):

                        record_errors.append(
                            "Duplicate content.name"
                        )

                    else:

                        seen_names.add(
                            normalized_name
                        )

                # Website can legitimately
                # be unavailable.

                website = content.get(
                    "website"
                )

                if (
                    website is not None
                    and not valid_url(
                        website
                    )
                ):

                    record_errors.append(
                        "Invalid content.website"
                    )

                # Founders must be a list.

                founders = content.get(
                    "founders"
                )

                if not isinstance(
                    founders,
                    list,
                ):

                    record_errors.append(
                        "Invalid content.founders"
                    )

                # Description can be null.

                description = content.get(
                    "description"
                )

                if (
                    description is not None
                    and not isinstance(
                        description,
                        str,
                    )
                ):

                    record_errors.append(
                        "Invalid content.description"
                    )

                # Founded year can be null.

                founded_year = content.get(
                    "founded_year"
                )

                if (
                    founded_year is not None
                    and not isinstance(
                        founded_year,
                        int,
                    )
                ):

                    record_errors.append(
                        "Invalid content.founded_year"
                    )

            # --------------------------------
            # Processing
            # --------------------------------

            processing = record.get(
                "processing"
            )

            if not isinstance(
                processing,
                dict,
            ):

                record_errors.append(
                    "Invalid processing"
                )

            elif (
                processing.get(
                    "status"
                )
                != "VALIDATED"
            ):

                record_errors.append(
                    "Processing not VALIDATED"
                )

            # --------------------------------
            # collectedAt
            # --------------------------------

            if not isinstance(
                record.get(
                    "collectedAt"
                ),
                str,
            ):

                record_errors.append(
                    "Missing collectedAt"
                )

        # --------------------------------
        # Result
        # --------------------------------

        if record_errors:

            failed += 1

            errors.append(
                {
                    "record": index,
                    "errors": record_errors,
                }
            )

        else:

            passed += 1

    print()
    print(
        "========== AUDIT SUMMARY =========="
    )

    print(
        "TOTAL:",
        len(records),
    )

    print(
        "PASSED:",
        passed,
    )

    print(
        "FAILED:",
        failed,
    )

    print(
        "UNIQUE RECORD IDS:",
        len(seen_ids),
    )

    print(
        "UNIQUE STARTUP NAMES:",
        len(seen_names),
    )

    if errors:

        print()
        print(
            "ERROR DETAILS:"
        )

        for error in errors[:20]:

            print(
                error
            )

        raise AssertionError(
            "Startup dataset audit failed"
        )

    if len(records) < 1000:

        raise AssertionError(
            "Startup dataset has fewer "
            "than 1,000 records"
        )

    print()
    print(
        "STARTUP DATASET AUDIT: PASS"
    )


if __name__ == "__main__":
    main()