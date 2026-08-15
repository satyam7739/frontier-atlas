import os
import json
import pytest
import requests


PRODUCTHUNT_API = "https://api.producthunt.com/v2/api/graphql"


@pytest.mark.integration
def test_producthunt_api():

    token = os.environ.get("PRODUCTHUNT_TOKEN")

    if not token or token == "YOUR_TOKEN_HERE":
        pytest.skip(
            "PRODUCTHUNT_TOKEN is not configured"
        )

    query = """
    query {
        posts(first: 1) {
            edges {
                node {
                    id
                    name
                }
            }
        }
    }
    """

    response = requests.post(
        PRODUCTHUNT_API,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "query": query
        },
        timeout=30,
    )

    assert response.status_code == 200

    data = response.json()

    assert "errors" not in data

    posts = (
        data
        .get("data", {})
        .get("posts", {})
        .get("edges", [])
    )

    assert len(posts) > 0

    node = posts[0].get("node", {})

    assert node.get("id")
    assert node.get("name")