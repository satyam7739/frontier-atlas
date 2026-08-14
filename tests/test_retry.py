import asyncio

from src.utils.retry import (
    retry_request,
)


class FakeHTTPError(Exception):

    def __init__(
        self,
        status_code: int,
    ):
        self.status_code = status_code

        super().__init__(
            f"HTTP {status_code}"
        )


async def test_429():

    attempts = 0

    async def request():

        nonlocal attempts

        attempts += 1

        print(
            f"429 request attempt: {attempts}"
        )

        if attempts < 3:
            raise FakeHTTPError(429)

        return "SUCCESS"

    result = await retry_request(
        request,
        max_attempts=5,
    )

    print(
        "429 RESULT:",
        result,
    )


async def test_503():

    attempts = 0

    async def request():

        nonlocal attempts

        attempts += 1

        print(
            f"503 request attempt: {attempts}"
        )

        if attempts < 2:
            raise FakeHTTPError(503)

        return "SUCCESS"

    result = await retry_request(
        request,
        max_attempts=5,
    )

    print(
        "503 RESULT:",
        result,
    )


async def test_timeout():

    attempts = 0

    async def request():

        nonlocal attempts

        attempts += 1

        print(
            f"Timeout attempt: {attempts}"
        )

        if attempts < 3:
            raise TimeoutError(
                "Request timed out"
            )

        return "SUCCESS"

    result = await retry_request(
        request,
        max_attempts=5,
    )

    print(
        "TIMEOUT RESULT:",
        result,
    )


async def test_connection_error():

    attempts = 0

    async def request():

        nonlocal attempts

        attempts += 1

        print(
            f"Connection attempt: {attempts}"
        )

        if attempts < 3:
            raise ConnectionError(
                "Connection failed"
            )

        return "SUCCESS"

    result = await retry_request(
        request,
        max_attempts=5,
    )

    print(
        "CONNECTION RESULT:",
        result,
    )


async def test_non_retryable():

    attempts = 0

    async def request():

        nonlocal attempts

        attempts += 1

        print(
            f"401 request attempt: {attempts}"
        )

        raise FakeHTTPError(401)

    try:

        await retry_request(
            request,
            max_attempts=5,
        )

    except FakeHTTPError as error:

        print(
            "401 correctly NOT retried"
        )

        print(
            "Attempts:",
            attempts,
        )


async def main():

    print("\n========== 429 ==========")
    await test_429()

    print("\n========== 503 ==========")
    await test_503()

    print("\n========== TIMEOUT ==========")
    await test_timeout()

    print(
        "\n========== CONNECTION ERROR =========="
    )
    await test_connection_error()

    print(
        "\n========== NON-RETRYABLE 401 =========="
    )
    await test_non_retryable()


if __name__ == "__main__":
    asyncio.run(main())