from src.startups.startup_sources import (
    STARTUP_SOURCES,
)


def main():

    print()
    print(
        "========== STARTUP SOURCES =========="
    )

    print(
        "TOTAL:",
        len(STARTUP_SOURCES),
    )

    for source in STARTUP_SOURCES:

        print()
        print(
            "SOURCE:",
            source.name,
        )

        print(
            "URL:",
            source.url,
        )

    assert len(
        STARTUP_SOURCES
    ) >= 2

    print()
    print(
        "STARTUP SOURCE TEST: PASS"
    )


if __name__ == "__main__":
    main()