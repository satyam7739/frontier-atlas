from src.storage.jsonl_store import (
    JSONLStore,
)


def main():

    store = JSONLStore(
        "data/test_record_id.jsonl"
    )

    record = {
        "recordId": (
            "abc123"
        ),

        "schemaVersion": "1.0",

        "recordType": "LLM_EXTRACTED",

        "source": {
            "name": "Example Source",
            "url": "https://example.com",
        },

        "content": {
            "title": "Example AI",
            "description": (
                "Example AI company."
            ),
        },

        "llm": {
            "provider": "Groq",
        },

        "processing": {
            "status": "VALIDATED",
        },

        "collectedAt": (
            "2026-08-11T00:00:00+00:00"
        ),
    }

    first = store.append(
        record
    )

    second = store.append(
        record
    )

    print(
        "FIRST:",
        first,
    )

    print(
        "SECOND:",
        second,
    )

    print(
        "CONTAINS:",
        store.contains(record),
    )

    print(
        "COUNT:",
        store.count(),
    )


if __name__ == "__main__":
    main()