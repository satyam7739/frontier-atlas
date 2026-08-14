import asyncio

from src.startups.startup_api import (
    fetch_json,
)


async def main():

    print()
    print(
        "========== STARTUP API TEST =========="
    )

    # Public JSON endpoint used only
    # to verify our HTTP/JSON layer.
    url = (
        "https://jsonplaceholder.typicode.com/"
        "posts"
    )

    data = await fetch_json(
        url
    )

    print(
        "RESPONSE TYPE:",
        type(data).__name__,
    )

    if isinstance(
        data,
        list,
    ):

        print(
            "ITEMS:",
            len(data),
        )

        if data:

            print(
                "FIRST ITEM:",
                data[0],
            )

    assert isinstance(
        data,
        list,
    )

    assert len(data) > 0

    print()
    print(
        "STARTUP API HTTP LAYER: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())