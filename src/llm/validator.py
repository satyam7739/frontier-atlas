import re
from urllib.parse import urlparse

from src.storage.schema import (
    CURRENT_SCHEMA_VERSION,
)


REQUIRED_FIELDS = {
    "recordId",
    "schemaVersion",
    "recordType",
    "source",
    "content",
    "llm",
    "processing",
    "collectedAt",
}


def normalize_url(
    value: str | None,
) -> str | None:
    """
    Normalize a URL returned by an LLM.

    Handles:
        https://example.com
        [https://example.com](https://example.com)
        `https://example.com`
    """

    if not isinstance(
        value,
        str,
    ):
        return None

    value = value.strip()

    if not value:
        return None

    # --------------------------------
    # Handle Markdown links
    # --------------------------------
    #
    # [https://example.com](https://example.com)
    #

    markdown_match = re.fullmatch(
        r"\[.*?\]\((https?://[^)]+)\)",
        value,
        re.IGNORECASE,
    )

    if markdown_match:
        value = markdown_match.group(1)

    # --------------------------------
    # Remove backticks
    # --------------------------------

    value = value.strip(
        "` \t\r\n"
    )

    # --------------------------------
    # Extract HTTP/HTTPS URL
    # --------------------------------

    url_match = re.search(
        r"https?://[^\s\]\)>`]+",
        value,
        re.IGNORECASE,
    )

    if not url_match:
        return None

    value = url_match.group(0)

    # --------------------------------
    # Remove trailing punctuation
    # --------------------------------

    value = value.rstrip(
        ".,;:!?\"'"
    )

    if not value:
        return None

    # --------------------------------
    # Final scheme check
    # --------------------------------

    if not (
        value.lower().startswith(
            "http://"
        )
        or value.lower().startswith(
            "https://"
        )
    ):
        return None

    return value


def is_valid_url(
    value: str | None,
) -> bool:
    """
    Check whether a value is a valid
    HTTP/HTTPS URL.
    """

    normalized = normalize_url(
        value
    )

    if normalized is None:
        return False

    try:
        parsed = urlparse(
            normalized
        )

    except ValueError:
        return False

    return (
        parsed.scheme.lower()
        in (
            "http",
            "https",
        )
        and bool(parsed.netloc)
    )


def validate_record(
    record: dict,
) -> tuple[bool, list[str]]:
    """
    Validate the complete internal record.
    """

    errors = []

    # --------------------------------
    # Record type
    # --------------------------------

    if not isinstance(
        record,
        dict,
    ):
        return False, [
            "Record must be a JSON object"
        ]

    # --------------------------------
    # Schema version
    # --------------------------------

    schema_version = record.get(
        "schemaVersion"
    )

    if (
        schema_version
        != CURRENT_SCHEMA_VERSION
    ):
        errors.append(
            "Unsupported schemaVersion: "
            f"{schema_version}"
        )

    # --------------------------------
    # Required fields
    # --------------------------------

    missing = (
        REQUIRED_FIELDS
        - record.keys()
    )

    if missing:
        errors.extend(
            f"Missing field: {field}"
            for field in sorted(
                missing
            )
        )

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

        errors.append(
            "recordId must be a "
            "non-empty string"
        )

    # --------------------------------
    # Record type
    # --------------------------------

    record_type = record.get(
        "recordType"
    )

    if not isinstance(
        record_type,
        str,
    ) or not record_type.strip():

        errors.append(
            "recordType must be a "
            "non-empty string"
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

        errors.append(
            "source must be an object"
        )

    else:

        source_name = source.get(
            "name"
        )

        if not isinstance(
            source_name,
            str,
        ) or not source_name.strip():

            errors.append(
                "source.name must be a "
                "non-empty string"
            )

        source_url = source.get(
            "url"
        )

        if not is_valid_url(
            source_url
        ):

            errors.append(
                "source.url must be a valid "
                "HTTP/HTTPS URL"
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

        errors.append(
            "content must be an object"
        )

    else:

        title = content.get(
            "title"
        )

        description = content.get(
            "description"
        )

        if (
            title is not None
            and not isinstance(
                title,
                str,
            )
        ):

            errors.append(
                "content.title must be "
                "a string or null"
            )

        if (
            description is not None
            and not isinstance(
                description,
                str,
            )
        ):

            errors.append(
                "content.description "
                "must be a string or null"
            )

    # --------------------------------
    # LLM metadata
    # --------------------------------

    llm = record.get(
        "llm"
    )

    if not isinstance(
        llm,
        dict,
    ):

        errors.append(
            "llm must be an object"
        )

    else:

        provider = llm.get(
            "provider"
        )

        if not isinstance(
            provider,
            str,
        ) or not provider.strip():

            errors.append(
                "llm.provider must be a "
                "non-empty string"
            )

    # --------------------------------
    # Processing metadata
    # --------------------------------

    processing = record.get(
        "processing"
    )

    if not isinstance(
        processing,
        dict,
    ):

        errors.append(
            "processing must be an object"
        )

    else:

        status = processing.get(
            "status"
        )

        if not isinstance(
            status,
            str,
        ) or not status.strip():

            errors.append(
                "processing.status must be "
                "a non-empty string"
            )

    # --------------------------------
    # Collected timestamp
    # --------------------------------

    collected_at = record.get(
        "collectedAt"
    )

    if not isinstance(
        collected_at,
        str,
    ) or not collected_at.strip():

        errors.append(
            "collectedAt must be a "
            "non-empty string"
        )

    # --------------------------------
    # Final result
    # --------------------------------

    return (
        len(errors) == 0,
        errors,
    )