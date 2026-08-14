import hashlib


def generate_record_id(
    source_name: str,
    source_url: str | None,
) -> str:
    """
    Generate a deterministic record ID.

    The same source name + URL will always
    produce the same ID.
    """

    name = (
        source_name
        if isinstance(source_name, str)
        else ""
    )

    url = (
        source_url
        if isinstance(source_url, str)
        else ""
    )

    value = (
        name.strip().lower()
        + "|"
        + url.strip().lower()
    )

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()