
"""Fetch sample posts and normalize them with error handling."""

import logging
from typing import Any

import requests

API_URL = "https://jsonplaceholder.typicode.com/posts"
TIMEOUT_SECONDS = 10

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# Mock documents used when the API is unavailable
FALLBACK_DOCUMENTS = [
    {
        "doc_id": 9001,
        "title": "Fallback: Password reset guide",
        "content": "Contact the IT helpdesk to request a password reset.",
        "word_count": 9
    },
    {
        "doc_id": 9002,
        "title": "Fallback: Remote work guidance",
        "content": "Check the employee handbook or contact HR for remote work guidance.",
        "word_count": 11
    }
]


def normalize_post(post: Any) -> dict[str, Any]:
    """Validate and convert an API post into a clean document."""

    if not isinstance(post, dict):
        raise ValueError("Each post must be a dictionary.")

    required_fields = ["id", "title", "body"]

    for field in required_fields:
        if field not in post:
            raise ValueError(f"Missing required field: {field}")

    title = post["title"]
    body = post["body"]

    if not isinstance(title, str) or not isinstance(body, str):
        raise ValueError("Title and body must be strings.")

    return {
        "doc_id": post["id"],
        "title": title.strip(),
        "content": body.replace("\n", " ").strip(),
        "word_count": len(body.split())
    }


def fetch_posts(url: str = API_URL) -> list[dict[str, Any]]:
    """Fetch the first five posts or return fallback documents."""

    logger.info("Starting API request: %s", url)

    try:
        response = requests.get(
            url,
            timeout=TIMEOUT_SECONDS
        )

        # Raise an exception for unsuccessful HTTP status codes.
        response.raise_for_status()

        posts = response.json()

        if not isinstance(posts, list):
            raise ValueError("Expected a JSON list from the API.")

        if not posts:
            raise ValueError("The API returned an empty list.")

        # Process only the first five posts.
        documents = [
            normalize_post(post)
            for post in posts[:5]
        ]

        logger.info(
            "API request successful. Retrieved %d documents.",
            len(documents)
        )

        return documents

    except requests.exceptions.Timeout:
        logger.exception("API request timed out.")

    except requests.exceptions.ConnectionError:
        logger.exception("Connection to API failed.")

    except requests.exceptions.HTTPError:
        logger.exception("API returned an HTTP error.")

    except (
        requests.exceptions.RequestException,
        ValueError,
        TypeError
    ) as error:
        logger.exception("API response processing failed: %s", error)

    # Graceful fallback if the request fails.
    logger.warning("Using fallback documents.")

    return [
        document.copy()
        for document in FALLBACK_DOCUMENTS
    ]


def main() -> None:
    """Execute the API client and display retrieved documents."""

    documents = fetch_posts()

    print("\nRetrieved Documents:\n")

    for document in documents:
        print(document)


if __name__ == "__main__":
    main()
