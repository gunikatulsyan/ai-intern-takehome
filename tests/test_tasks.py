
import unittest
from unittest.mock import Mock, patch

import requests

from task1_nlp_cleaner import (
    clean_tickets,
    preprocess_text,
    stem_word
)

from task2_api_client import fetch_posts


class TestNlpCleaner(unittest.TestCase):

    def test_deduplicates_and_discards_invalid_queries(self):
        rows = [
            {
                "ticket_id": "1",
                "category": "IT",
                "query": " Hello <br> WORLD! ",
                "status": "open"
            },
            {
                "ticket_id": "1",
                "category": "IT",
                "query": "duplicate",
                "status": "open"
            },
            {
                "ticket_id": "2",
                "category": "HR",
                "query": "   ",
                "status": "open"
            },
            {
                "ticket_id": "3",
                "category": "HR",
                "query": None,
                "status": "open"
            }
        ]

        result = clean_tickets(rows)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["query"], "Hello WORLD!")

    def test_html_only_query_is_removed(self):
        rows = [
            {
                "ticket_id": "1",
                "category": "IT",
                "query": "<br><p></p>"
            }
        ]

        self.assertEqual(clean_tickets(rows), [])

    def test_stop_words_and_punctuation_removed(self):
        result = preprocess_text("How do I reset my VPN?")

        self.assertEqual(result, ["reset", "vpn"])

    def test_stemming_bonus(self):
        self.assertEqual(stem_word("studies"), "study")
        self.assertEqual(stem_word("running"), "run")
        self.assertEqual(stem_word("days"), "day")

    def test_unicode_tokenization(self):
        result = preprocess_text("Café test_123!")

        self.assertEqual(result, ["café", "test", "123"])


class TestApiClient(unittest.TestCase):

    def create_response(self, data):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = data
        return response

    @patch("task2_api_client.requests.get")
    def test_success_returns_first_five_posts(self, mock_get):

        posts = [
            {
                "id": i,
                "title": f" title {i} ",
                "body": "one\ntwo three"
            }
            for i in range(1, 8)
        ]

        mock_get.return_value = self.create_response(posts)

        result = fetch_posts()

        self.assertEqual(len(result), 5)

        self.assertEqual(result[0], {
            "doc_id": 1,
            "title": "title 1",
            "content": "one two three",
            "word_count": 3
        })

        mock_get.assert_called_once_with(
            "https://jsonplaceholder.typicode.com/posts",
            timeout=10
        )

    @patch(
        "task2_api_client.requests.get",
        side_effect=requests.exceptions.ConnectionError
    )
    def test_connection_error_returns_fallback(self, mock_get):
        result = fetch_posts()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["doc_id"], 9001)

    @patch(
        "task2_api_client.requests.get",
        side_effect=requests.exceptions.Timeout
    )
    def test_timeout_returns_fallback(self, mock_get):
        result = fetch_posts()

        self.assertEqual(len(result), 2)

    @patch("task2_api_client.requests.get")
    def test_http_error_returns_fallback(self, mock_get):

        response = Mock()
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("500 Server Error")
        )

        mock_get.return_value = response

        result = fetch_posts()

        self.assertEqual(len(result), 2)

    @patch("task2_api_client.requests.get")
    def test_invalid_json_structure_returns_fallback(self, mock_get):

        mock_get.return_value = self.create_response({
            "unexpected": "object"
        })

        result = fetch_posts()

        self.assertEqual(len(result), 2)

    @patch("task2_api_client.requests.get")
    def test_missing_fields_returns_fallback(self, mock_get):

        mock_get.return_value = self.create_response([
            {
                "id": 1,
                "title": "Test title"
            }
        ])

        result = fetch_posts()

        self.assertEqual(len(result), 2)

    @patch("task2_api_client.requests.get")
    def test_invalid_field_types_returns_fallback(self, mock_get):

        mock_get.return_value = self.create_response([
            {
                "id": 1,
                "title": 123,
                "body": "Test content"
            }
        ])

        result = fetch_posts()

        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()
