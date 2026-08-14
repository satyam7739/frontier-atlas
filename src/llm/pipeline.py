from datetime import datetime, timezone

from src.llm.chunker import (
    chunk_text,
)

from src.llm.orchestrator import (
    run_with_fallback,
)

from src.llm.gemini_provider import (
    generate_structured_with_gemini,
)

from src.llm.groq_provider import (
    generate_structured_with_groq,
)

from src.llm.deepseek_provider import (
    generate_structured_with_deepseek,
)

from src.llm.validator import (
    normalize_url,
    validate_record,
)

from src.utils.record_id import (
    generate_record_id,
)

from src.storage.schema import (
    CURRENT_SCHEMA_VERSION,
)


# ============================================================
# EXTRACT FROM CONTENT
# ============================================================

async def _extract_from_content(
    content: str,
    providers,
) -> dict:
    """
    Extract structured information from content.

    Small content:
        Process directly.

    Large content:
        Split intelligently and process each chunk.

    If a provider reports HTTP 413:
        Re-chunk into smaller pieces and retry.
    """

    MAX_CHARS = 12000
    REDUCED_MAX_CHARS = 6000

    # ========================================================
    # Validate content
    # ========================================================

    if not isinstance(
        content,
        str,
    ):

        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": [
                "Content is not a string"
            ],
        }

    content = content.strip()

    if not content:

        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": [
                "Content is empty"
            ],
        }

    # ========================================================
    # Initial intelligent chunking
    # ========================================================

    chunks = chunk_text(
        content,
        max_chars=MAX_CHARS,
    )

    if not chunks:

        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": [
                "Unable to create content chunks"
            ],
        }

    # ========================================================
    # Small-content path
    # ========================================================

    if len(chunks) == 1:

        result = await run_with_fallback(
            chunks[0].text,
            providers,
        )

        if result.get("success"):

            return result

        # ----------------------------------------------------
        # Check whether the failure was caused by 413.
        # ----------------------------------------------------

        errors = result.get(
            "errors",
            [],
        )

        has_413 = any(
            isinstance(
                error,
                dict,
            )
            and error.get(
                "status_code"
            ) == 413
            for error in errors
        )

        if not has_413:

            return result

        # ----------------------------------------------------
        # 413:
        # Re-chunk into smaller pieces.
        # ----------------------------------------------------

        chunks = chunk_text(
            content,
            max_chars=REDUCED_MAX_CHARS,
        )

        if not chunks:

            return {
                "success": False,
                "provider": None,
                "data": None,
                "errors": [
                    "413 received and "
                    "re-chunking failed"
                ],
            }

    # ========================================================
    # Process chunks
    # ========================================================

    extracted_parts = []

    successful_providers = []

    errors = []

    for chunk in chunks:

        result = await run_with_fallback(
            chunk.text,
            providers,
        )

        # ----------------------------------------------------
        # Successful chunk
        # ----------------------------------------------------

        if result.get("success"):

            data = result.get(
                "data"
            )

            if isinstance(
                data,
                dict,
            ):

                extracted_parts.append(
                    data
                )

            provider = result.get(
                "provider"
            )

            if provider:

                successful_providers.append(
                    provider
                )

            continue

        # ----------------------------------------------------
        # Failed chunk
        # ----------------------------------------------------

        chunk_errors = result.get(
            "errors",
            [],
        )

        if chunk_errors:

            errors.extend(
                chunk_errors
            )

        # ----------------------------------------------------
        # Explicit 413 handling
        # ----------------------------------------------------

        has_413 = any(
            isinstance(
                error,
                dict,
            )
            and error.get(
                "status_code"
            ) == 413
            for error in chunk_errors
        )

        if not has_413:

            continue

        # ----------------------------------------------------
        # Re-chunk oversized chunk
        # ----------------------------------------------------

        smaller_chunks = chunk_text(
            chunk.text,
            max_chars=REDUCED_MAX_CHARS,
        )

        if len(smaller_chunks) <= 1:

            continue

        for smaller_chunk in smaller_chunks:

            smaller_result = (
                await run_with_fallback(
                    smaller_chunk.text,
                    providers,
                )
            )

            if smaller_result.get(
                "success"
            ):

                data = (
                    smaller_result.get(
                        "data"
                    )
                )

                if isinstance(
                    data,
                    dict,
                ):

                    extracted_parts.append(
                        data
                    )

                provider = (
                    smaller_result.get(
                        "provider"
                    )
                )

                if provider:

                    successful_providers.append(
                        provider
                    )

            else:

                errors.extend(
                    smaller_result.get(
                        "errors",
                        [],
                    )
                )

    # ========================================================
    # Nothing extracted
    # ========================================================

    if not extracted_parts:

        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": (
                errors
                or [
                    "All content chunks failed"
                ]
            ),
        }

    # ========================================================
    # Merge structured results
    # ========================================================

    merged = {
        "title": None,
        "description": None,
        "sourceUrl": None,
    }

    for part in extracted_parts:

        # ----------------------------------------------------
        # Title
        # ----------------------------------------------------

        if (
            not merged["title"]
            and isinstance(
                part.get("title"),
                str,
            )
        ):

            merged["title"] = (
                part["title"].strip()
            )

        # ----------------------------------------------------
        # Description
        # ----------------------------------------------------

        if (
            not merged["description"]
            and isinstance(
                part.get(
                    "description"
                ),
                str,
            )
        ):

            merged["description"] = (
                part["description"].strip()
            )

        # ----------------------------------------------------
        # Source URL
        # ----------------------------------------------------

        if (
            not merged["sourceUrl"]
            and isinstance(
                part.get(
                    "sourceUrl"
                ),
                str,
            )
        ):

            merged["sourceUrl"] = (
                part["sourceUrl"].strip()
            )

    # ========================================================
    # Determine successful provider
    # ========================================================

    successful_provider = None

    if successful_providers:

        successful_provider = max(
            set(
                successful_providers
            ),
            key=successful_providers.count,
        )

    # ========================================================
    # Return
    # ========================================================

    return {
        "success": True,
        "provider": successful_provider,
        "data": merged,
        "errors": errors,
    }


# ============================================================
# EXTRACT + VALIDATE
# ============================================================

async def extract_and_validate(
    content: str,
    source_name: str,
    source_url: str | None = None,
):

    # ========================================================
    # 1. Configure providers
    # ========================================================

    providers = [
        (
            "Gemini",
            generate_structured_with_gemini,
        ),
        (
            "Groq",
            generate_structured_with_groq,
        ),
        (
            "DeepSeek",
            generate_structured_with_deepseek,
        ),
    ]

    # ========================================================
    # 2. Run extraction
    # ========================================================

    result = await _extract_from_content(
        content,
        providers,
    )

    if not result["success"]:

        return {
            "success": False,
            "provider": None,
            "record": None,
            "errors": result["errors"],
        }

    # ========================================================
    # 3. Get extracted data
    # ========================================================

    extracted = result["data"]

    if not isinstance(
        extracted,
        dict,
    ):

        return {
            "success": False,
            "provider": result["provider"],
            "record": None,
            "errors": [
                "LLM returned invalid structured data"
            ],
        }

    # ========================================================
    # 4. Determine authoritative URL
    # ========================================================

    if source_url:

        normalized_source_url = (
            normalize_url(
                source_url
            )
        )

    else:

        normalized_source_url = (
            normalize_url(
                extracted.get(
                    "sourceUrl"
                )
            )
        )

    # ========================================================
    # 5. Generate record ID
    # ========================================================

    record_id = generate_record_id(
        source_name,
        normalized_source_url,
    )

    # ========================================================
    # 6. Build record
    # ========================================================

    record = {

        "recordId": record_id,

        "schemaVersion": (
            CURRENT_SCHEMA_VERSION
        ),

        "recordType": "LLM_EXTRACTED",

        "source": {
            "name": source_name,
            "url": normalized_source_url,
        },

        "content": {

            "title": extracted.get(
                "title"
            ),

            "description": extracted.get(
                "description"
            ),
        },

        "llm": {
            "provider": result["provider"],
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

    # ========================================================
    # 7. Validate
    # ========================================================

    is_valid, errors = validate_record(
        record
    )

    if not is_valid:

        return {
            "success": False,
            "provider": result["provider"],
            "record": None,
            "errors": errors,
        }

    # ========================================================
    # 8. Success
    # ========================================================

    return {
        "success": True,
        "provider": result["provider"],
        "record": record,
        "errors": [],
    }