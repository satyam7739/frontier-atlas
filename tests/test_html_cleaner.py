from src.ingestion.html_cleaner import (
    HTMLCleaner,
)


def main():

    html = """
    <html>
        <head>
            <title>Frontier AI</title>

            <style>
                body {
                    display: none;
                }
            </style>

            <script>
                console.log("ignore this");
            </script>
        </head>

        <body>

            <nav>
                Home
                About
                Contact
            </nav>

            <main>

                <h1>Frontier AI</h1>

                <p>
                    Frontier AI builds
                    AI tools for developers.
                </p>

            </main>

        </body>
    </html>
    """

    text = HTMLCleaner.extract_text(
        html
    )

    print()
    print(
        "========== HTML CLEANER =========="
    )

    print(text)

    print()
    print(
        "HAS TITLE:",
        "Frontier AI" in text,
    )

    print(
        "HAS DESCRIPTION:",
        "AI tools for developers." in text,
    )

    print(
        "HAS SCRIPT:",
        "console.log" in text,
    )

    assert (
        "Frontier AI" in text
    )

    assert (
        "AI tools for developers."
        in text
    )

    assert (
        "console.log" not in text
    )

    print()
    print(
        "HTML CLEANER TEST: PASS"
    )


if __name__ == "__main__":
    main()
    