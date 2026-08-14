from src.utils.record_id import (
    generate_record_id,
)


def main():

    first = generate_record_id(
        "Example Source",
        "https://example.com",
    )

    second = generate_record_id(
        "Example Source",
        "https://example.com",
    )

    different = generate_record_id(
        "Different Source",
        "https://example.com",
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
        "SAME:",
        first == second,
    )

    print(
        "DIFFERENT:",
        different,
    )

    print(
        "DIFFERENT ID:",
        first != different,
    )


if __name__ == "__main__":
    main()