from datetime import datetime
from urllib.parse import urlparse

from src.storage.pipeline_store import (
    PipelineStore,
)


def is_valid_url(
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
        parsed = urlparse(value)
    except ValueError:
        return False

    return (
        parsed.scheme in (
            "http",
            "https",
        )
        and bool(parsed.netloc)
    )


def main():

    store = PipelineStore(
        "data/real_signals.jsonl"
    )

    records = store.read_all()

    print()
    print(
        "========== RECORD QUALITY AUDIT =========="
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

    passed = 0
    failed = 0

    errors = []

    seen_urls = set()
    seen_ids = set()

    for index, record in enumerate(
        records,
        start=1,
    ):

        record_errors = []

        print()
        print(
            f"RECORD {index}"
        )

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

            if record.get(
                "schemaVersion"
            ) != "1.0":

                record_errors.append(
                    "Invalid schemaVersion"
                )

            # --------------------------------
            # Record type
            # --------------------------------

            if not isinstance(
                record.get(
                    "recordType"
                ),
                str,
            ):

                record_errors.append(
                    "Missing recordType"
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
                    "Invalid source object"
                )

            else:

                source_name = source.get(
                    "name"
                )

                if not isinstance(
                    source_name,
                    str,
                ) or not source_name.strip():

                    record_errors.append(
                        "Missing source.name"
                    )

                source_url = source.get(
                    "url"
                )

                if not is_valid_url(
                    source_url
                ):

                    record_errors.append(
                        "Invalid source.url"
                    )

                else:

                    normalized_url = (
                        source_url.lower()
                        .strip()
                    )

                    if normalized_url in seen_urls:

                        record_errors.append(
                            "Duplicate source.url"
                        )

                    else:

                        seen_urls.add(
                            normalized_url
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
                    "Invalid content object"
                )

            else:

                title = content.get(
                    "title"
                )

                if not isinstance(
                    title,
                    str,
                ) or not title.strip():

                    record_errors.append(
                        "Missing content.title"
                    )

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

            # --------------------------------
            # LLM
            # --------------------------------

            llm = record.get(
                "llm"
            )

            if not isinstance(
                llm,
                dict,
            ):

                record_errors.append(
                    "Invalid llm object"
                )

            else:

                provider = llm.get(
                    "provider"
                )

                if not isinstance(
                    provider,
                    str,
                ) or not provider.strip():

                    record_errors.append(
                        "Missing llm.provider"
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
                    "Invalid processing object"
                )

            else:

                status = processing.get(
                    "status"
                )

                if status != "VALIDATED":

                    record_errors.append(
                        "Processing status is not VALIDATED"
                    )

            # --------------------------------
            # collectedAt
            # --------------------------------

            collected_at = record.get(
                "collectedAt"
            )

            if not isinstance(
                collected_at,
                str,
            ):

                record_errors.append(
                    "Missing collectedAt"
                )

            else:

                try:

                    parsed_date = (
                        datetime.fromisoformat(
                            collected_at.replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    )

                    if (
                        parsed_date.tzinfo
                        is None
                    ):

                        record_errors.append(
                            "collectedAt has no timezone"
                        )

                except ValueError:

                    record_errors.append(
                        "Invalid collectedAt"
                    )

        # --------------------------------
        # Record result
        # --------------------------------

        if record_errors:

            failed += 1

            errors.append(
                {
                    "record": index,
                    "errors": record_errors,
                }
            )

            print(
                "STATUS: FAIL"
            )

            for error in record_errors:

                print(
                    " -",
                    error,
                )

        else:

            passed += 1

            print(
                "STATUS: PASS"
            )

    # --------------------------------
    # Final summary
    # --------------------------------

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
        "UNIQUE URLS:",
        len(seen_urls),
    )

    print(
        "UNIQUE RECORD IDS:",
        len(seen_ids),
    )

    print()

    if errors:

        print(
            "ERROR DETAILS:"
        )

        for error in errors:

            print(
                error
            )

        raise AssertionError(
            "Record quality audit failed"
        )

    print(
        "RECORD QUALITY AUDIT: PASS"
    )


if __name__ == "__main__":
    main()