from bs4 import BeautifulSoup


class HTMLCleaner:
    """
    Convert raw HTML into clean readable text.
    """

    @staticmethod
    def extract_text(
        html: str,
    ) -> str:
        """
        Extract meaningful visible text
        from an HTML document.
        """

        if not isinstance(
            html,
            str,
        ):
            raise TypeError(
                "html must be a string"
            )

        if not html.strip():
            return ""

        soup = BeautifulSoup(
            html,
            "html.parser",
        )

        # Remove elements that normally
        # contain non-content information.
        for element in soup(
            [
                "script",
                "style",
                "noscript",
                "template",
                "svg",
            ]
        ):
            element.decompose()

        # Extract visible text.
        text = soup.get_text(
            separator="\n"
        )

        # Normalize whitespace.
        lines = []

        for line in text.splitlines():

            line = " ".join(
                line.split()
            )

            if line:
                lines.append(line)

        return "\n".join(lines)
    