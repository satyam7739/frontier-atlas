from src.research.paper_sources import (
    RESEARCH_SOURCES,
)


def main():

    print(
        "========== RESEARCH SOURCES =========="
    )

    print(
        "TOTAL:",
        len(RESEARCH_SOURCES),
    )

    for source in RESEARCH_SOURCES:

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
        RESEARCH_SOURCES
    ) >= 4

    print()
    print(
        "RESEARCH SOURCE TEST: PASS"
    )


if __name__ == "__main__":
    main()