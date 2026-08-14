from src.research.paper_enrichment import (
    GitHubEnrichment,
    apply_github_enrichment,
)


def main():

    record = {
        "recordType": "RESEARCH_PAPER",
        "content": {
            "title": "Example Paper",
            "authors": ["Author One"],
            "paper_url": (
                "https://arxiv.org/abs/1234.5678"
            ),
        },
    }

    enrichment = GitHubEnrichment(
        repository="openai/openai-python",
        url=(
            "https://github.com/"
            "openai/openai-python"
        ),
        stars=31335,
        verified=True,
    )

    result = apply_github_enrichment(
        record,
        enrichment,
    )

    print()
    print(
        "========== PAPER ENRICHMENT =========="
    )

    print(
        "TITLE:",
        result["content"]["title"],
    )

    print(
        "GITHUB:",
        result["content"]["github_url"],
    )

    print(
        "STARS:",
        result["content"]["github_stars"],
    )

    print(
        "VERIFIED:",
        result["content"]["github_verified"],
    )

    assert (
        result["content"]["github_url"]
        == "https://github.com/"
        "openai/openai-python"
    )

    assert (
        result["content"]["github_stars"]
        == 31335
    )

    assert (
        result["content"]["github_verified"]
        is True
    )

    print()
    print(
        "PAPER ENRICHMENT TEST: PASS"
    )


if __name__ == "__main__":
    main()