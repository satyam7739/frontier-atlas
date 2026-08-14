from src.startups.startup_fetcher import (
    normalize_startup,
)


def main():

    data = {
        "name": "Example AI",
        "website": "https://example.ai",
        "description": (
            "AI software company"
        ),
        "founders": [
            "Founder One",
            "Founder Two",
        ],
        "funding": "$5M",
        "funding_stage": "Series A",
        "location": "Bangalore, India",
        "industry": "Artificial Intelligence",
        "founded_year": 2024,
    }

    startup = normalize_startup(
        data,
        "https://example.com/startup",
    )

    print()
    print(
        "========== STARTUP FETCHER =========="
    )

    print(
        "NAME:",
        startup.name,
    )

    print(
        "WEBSITE:",
        startup.website,
    )

    print(
        "FOUNDERS:",
        startup.founders,
    )

    print(
        "FUNDING:",
        startup.funding,
    )

    print(
        "STAGE:",
        startup.funding_stage,
    )

    print(
        "LOCATION:",
        startup.location,
    )

    print(
        "INDUSTRY:",
        startup.industry,
    )

    print(
        "FOUNDED:",
        startup.founded_year,
    )

    assert startup.name
    assert startup.website
    assert len(
        startup.founders
    ) == 2
    assert startup.founded_year == 2024

    print()
    print(
        "STARTUP FETCHER TEST: PASS"
    )


if __name__ == "__main__":
    main()