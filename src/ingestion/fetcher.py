import asyncio

import httpx


class FetchError(Exception):
    """
    Raised when a source cannot be fetched.
    """


class AsyncFetcher:
    """
    Asynchronous HTTP fetcher with timeout
    and retry support.
    """

    def __init__(
        self,
        timeout: float = 30.0,
        max_attempts: int = 3,
    ):
        self.timeout = timeout
        self.max_attempts = max_attempts

    async def fetch(
        self,
        url: str,
    ) -> str:
        """
        Fetch a URL and return its response body.
        """

        if not isinstance(
            url,
            str,
        ) or not url.strip():

            raise FetchError(
                "URL must be a non-empty string"
            )

        last_error = None

        for attempt in range(
            1,
            self.max_attempts + 1,
        ):

            try:

                async with httpx.AsyncClient(
                    timeout=self.timeout,
                    follow_redirects=True,
                    headers={
                        "User-Agent": (
                            "FrontierAtlas/1.0 "
                            "(research crawler)"
                        )
                    },
                ) as client:

                    response = await client.get(
                        url
                    )

                    response.raise_for_status()

                    return response.text

            except (
                httpx.TimeoutException,
                httpx.ConnectError,
                httpx.RemoteProtocolError,
            ) as error:

                last_error = error

                if (
                    attempt
                    < self.max_attempts
                ):

                    await asyncio.sleep(
                        2 ** (attempt - 1)
                    )

            except httpx.HTTPStatusError as error:

                status = (
                    error.response.status_code
                )

                # Retry temporary server/rate-limit
                # responses.

                if status in {
                    408,
                    429,
                } or 500 <= status < 600:

                    last_error = error

                    if (
                        attempt
                        < self.max_attempts
                    ):

                        await asyncio.sleep(
                            2 ** (attempt - 1)
                        )

                        continue

                raise FetchError(
                    f"HTTP {status} while "
                    f"fetching {url}"
                ) from error

            except Exception as error:

                raise FetchError(
                    f"Failed to fetch {url}: "
                    f"{error}"
                ) from error

        raise FetchError(
            f"Failed after "
            f"{self.max_attempts} attempts: "
            f"{url}"
        ) from last_error