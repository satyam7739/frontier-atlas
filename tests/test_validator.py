from src.llm.validator import normalize_url


def main():

    markdown_url = (
        "[https://example.com]"
        "(https://example.com)"
    )

    normal_url = "https://example.com"

    print("Markdown URL:")
    print(normalize_url(markdown_url))

    print()

    print("Normal URL:")
    print(normalize_url(normal_url))


if __name__ == "__main__":
    main()