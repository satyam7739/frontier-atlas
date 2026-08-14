from src.storage.jsonl_store import (
    JSONLStore,
)


def main():

    store = JSONLStore(
        "data/test_records.jsonl"
    )

    record = {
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
            "provider": "Gemini",
        },

        "collectedAt": (
            "2026-08-10T19:00:00+00:00"
        ),
    }

    first = store.append(
        record
    )

    second = store.append(
        record
    )

    print(
        "First insert:",
        first,
    )

    print(
        "Second insert:",
        second,
    )

    print(
        "Total records:",
        store.count(),
    )


if __name__ == "__main__":
    main()