from src.llm.validator import (
    validate_record,
)


def valid_record():
    return {
        "recordId": "abc123",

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


def test_valid_record():

    record = valid_record()

    success, errors = validate_record(
        record
    )

    print()
    print("VALID RECORD:")
    print("SUCCESS:", success)
    print("ERRORS:", errors)


def test_missing_record_id():

    record = valid_record()

    del record["recordId"]

    success, errors = validate_record(
        record
    )

    print()
    print("MISSING RECORD ID:")
    print("SUCCESS:", success)
    print("ERRORS:", errors)


def test_invalid_url():

    record = valid_record()

    record["source"]["url"] = (
        "not-a-url"
    )

    success, errors = validate_record(
        record
    )

    print()
    print("INVALID URL:")
    print("SUCCESS:", success)
    print("ERRORS:", errors)


def test_wrong_schema():

    record = valid_record()

    record["schemaVersion"] = "99.0"

    success, errors = validate_record(
        record
    )

    print()
    print("WRONG SCHEMA:")
    print("SUCCESS:", success)
    print("ERRORS:", errors)


def test_missing_llm():

    record = valid_record()

    del record["llm"]

    success, errors = validate_record(
        record
    )

    print()
    print("MISSING LLM:")
    print("SUCCESS:", success)
    print("ERRORS:", errors)


def main():

    test_valid_record()

    test_missing_record_id()

    test_invalid_url()

    test_wrong_schema()

    test_missing_llm()


if __name__ == "__main__":
    main()