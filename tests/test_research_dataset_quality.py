from src.storage.pipeline_store import (
    PipelineStore,
)


def main():

    store = PipelineStore(
        "data/research_papers_enriched.jsonl"
    )

    records = store.read_all()

    print()
    print(
        "========== RESEARCH DATASET AUDIT =========="
    )

    print(
        "TOTAL RECORDS:",
        len(records),
    )

    passed = 0
    failed = 0
    errors = []

    seen_ids = set()
    seen_urls = set()

    for index, record in enumerate(
        records,
        start=1,
    ):

        record_errors = []

        if not isinstance(
            record,
            dict,
        ):

            record_errors.append(
                "Record is not an object"
            )

        else:

            # ----------------------------
            # Record ID
            # ----------------------------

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

            # ----------------------------
            # Record type
            # ----------------------------

            if (
                record.get(
                    "recordType"
                )
                != "RESEARCH_PAPER"
            ):

                record_errors.append(
                    "Invalid recordType"
                )

            # ----------------------------
            # Source
            # ----------------------------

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

                source_url = source.get(
                    "url"
                )

                if not isinstance(
                    source_url,
                    str,
                ) or not source_url.startswith(
                    "http"
                ):

                    record_errors.append(
                        "Invalid source.url"
                    )

                elif source_url in seen_urls:

                    record_errors.append(
                        "Duplicate source.url"
                    )

                else:

                    seen_urls.add(
                        source_url
                    )

            # ----------------------------
            # Content
            # ----------------------------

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

                authors = content.get(
                    "authors"
                )

                if not isinstance(
                    authors,
                    list,
                ):

                    record_errors.append(
                        "Invalid content.authors"
                    )

                paper_url = content.get(
                    "paper_url"
                )

                if not isinstance(
                    paper_url,
                    str,
                ) or not paper_url.startswith(
                    "http"
                ):

                    record_errors.append(
                        "Invalid content.paper_url"
                    )

                # GitHub fields are allowed
                # to be null when no verified
                # repository exists.

                github_url = content.get(
                    "github_url"
                )

                github_stars = content.get(
                    "github_stars"
                )

                github_verified = content.get(
                    "github_verified"
                )

                if (
                    github_url is not None
                    and not isinstance(
                        github_url,
                        str,
                    )
                ):

                    record_errors.append(
                        "Invalid github_url"
                    )

                if (
                    github_stars is not None
                    and not isinstance(
                        github_stars,
                        int,
                    )
                ):

                    record_errors.append(
                        "Invalid github_stars"
                    )

                if not isinstance(
                    github_verified,
                    bool,
                ):

                    record_errors.append(
                        "Invalid github_verified"
                    )

                if (
                    github_verified
                    and (
                        github_url is None
                        or github_stars is None
                    )
                ):

                    record_errors.append(
                        "Verified GitHub record "
                        "missing URL or stars"
                    )

            # ----------------------------
            # Processing
            # ----------------------------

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

        # ----------------------------
        # Result
        # ----------------------------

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
        "UNIQUE PAPER URLS:",
        len(seen_urls),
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
            "Research dataset audit failed"
        )

    print()
    print(
        "RESEARCH DATASET AUDIT: PASS"
    )


if __name__ == "__main__":
    main()