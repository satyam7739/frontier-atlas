import asyncio
import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv


load_dotenv()


API_URL = (
    "https://api.producthunt.com/v2/api/graphql"
)

OUTPUT_PATH = Path(
    "data/products_raw.jsonl"
)


QUERY = """
query Products($after: String) {
    posts(
        first: 100
        after: $after
        order: NEWEST
    ) {
        nodes {
            id
            name
            slug
            tagline
            description
            url
            website
            createdAt
            makers {
                name
                username
            }
        }

        pageInfo {
            hasNextPage
            endCursor
        }

        totalCount
    }
}
"""


async def fetch_products_page(
    client: httpx.AsyncClient,
    token: str,
    cursor: str | None,
) -> dict:

    response = await client.post(
        API_URL,
        headers={
            "Authorization": (
                f"Bearer {token}"
            ),
            "Content-Type": (
                "application/json"
            ),
            "Accept": "application/json",
        },
        json={
            "query": QUERY,
            "variables": {
                "after": cursor,
            },
        },
    )

    response.raise_for_status()

    payload = response.json()

    if payload.get("errors"):

        raise RuntimeError(
            str(
                payload["errors"]
            )
        )

    return payload["data"]["posts"]


async def main():

    print()
    print(
        "========== PRODUCT HUNT API =========="
    )

    token = os.getenv(
        "PRODUCT_HUNT_TOKEN"
    )

    if not token:

        raise RuntimeError(
            "PRODUCT_HUNT_TOKEN is not set"
        )

    products = {}

    cursor = None

    async with httpx.AsyncClient(
        timeout=30,
    ) as client:

        page = 0

        while True:

            page += 1

            try:

                result = (
                    await fetch_products_page(
                        client,
                        token,
                        cursor,
                    )
                )

            except Exception as error:

                print(
                    "API ERROR:",
                    error,
                )

                raise

            nodes = result.get(
                "nodes",
                []
            )

            for product in nodes:

                product_id = str(
                    product.get(
                        "id"
                    )
                )

                if (
                    not product_id
                    or product_id == "None"
                ):
                    continue

                products[
                    product_id
                ] = product

            print(
                f"PAGE {page}: "
                f"{len(nodes)} products | "
                f"TOTAL UNIQUE: "
                f"{len(products)}"
            )

            if (
                len(products)
                >= 1200
            ):

                break

            page_info = result.get(
                "pageInfo",
                {},
            )

            if not page_info.get(
                "hasNextPage"
            ):

                break

            cursor = page_info.get(
                "endCursor"
            )

            if not cursor:

                break

            await asyncio.sleep(
                0.2
            )

    # --------------------------------
    # Write raw products
    # --------------------------------

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        for product in (
            products.values()
        ):

            file.write(
                json.dumps(
                    product,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print()
    print(
        "========== PRODUCT API SUMMARY =========="
    )

    print(
        "TOTAL UNIQUE PRODUCTS:",
        len(products),
    )

    print(
        "OUTPUT:",
        OUTPUT_PATH,
    )

    if len(products) >= 1000:

        print(
            "PRODUCT COLLECTION: PASS"
        )

    else:

        raise RuntimeError(
            "Fewer than 1,000 products collected"
        )


if __name__ == "__main__":
    asyncio.run(main())