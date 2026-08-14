from src.llm.pipeline import (
    extract_and_validate,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


async def process_record(
    content: str,
    source_name: str,
    store: PipelineStore,
    source_url: str | None = None,
) -> dict:
    """
    Extract, validate, and persist one record.

    Returns:
        success   -> processing succeeded
        stored    -> new record was stored
        duplicate -> record already existed
        record    -> validated record
        errors    -> processing errors
    """

    # --------------------------------
    # 1. Validate input
    # --------------------------------

    if not isinstance(
        content,
        str,
    ) or not content.strip():

        return {
            "success": False,
            "stored": False,
            "duplicate": False,
            "record": None,
            "errors": [
                "Missing or empty content"
            ],
        }

    if not isinstance(
        source_name,
        str,
    ) or not source_name.strip():

        return {
            "success": False,
            "stored": False,
            "duplicate": False,
            "record": None,
            "errors": [
                "Missing source name"
            ],
        }

    # --------------------------------
    # 2. Extract + validate
    # --------------------------------

    result = await extract_and_validate(
        content,
        source_name,
        source_url=source_url,
    )

    if not result["success"]:

        return {
            "success": False,
            "stored": False,
            "duplicate": False,
            "record": None,
            "errors": result.get(
                "errors",
                [],
            ),
        }

    record = result["record"]

    # --------------------------------
    # 3. Check duplicate
    # --------------------------------

    if store.contains(record):

        return {
            "success": True,
            "stored": False,
            "duplicate": True,
            "record": record,
            "errors": [],
        }

    # --------------------------------
    # 4. Save record
    # --------------------------------

    stored = store.save(
        record
    )

    # --------------------------------
    # 5. Return result
    # --------------------------------

    return {
        "success": True,
        "stored": stored,
        "duplicate": not stored,
        "record": record,
        "errors": [],
    }