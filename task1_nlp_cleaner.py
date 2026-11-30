
"""Clean helpdesk tickets and perform basic NLP preprocessing."""

import json
import re
from collections import Counter
from html import unescape
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "data" / "support_tickets.json"
OUTPUT_PATH = BASE_DIR / "data" / "cleaned_tickets.json"

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by",
    "can", "do", "for", "from", "how", "i", "in", "is",
    "it", "me", "my", "of", "on", "or", "the", "this",
    "that", "to", "was", "what", "when", "where",
    "which", "who", "with", "you", "your", "after"
}


def remove_html_tags(text: str) -> str:
    """Remove HTML tags and decode HTML entities."""
    text = re.sub(r"<[^>]*>", " ", text)
    return unescape(text)


def clean_tickets(
    tickets: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Remove duplicates and invalid tickets, then clean query text."""

    cleaned = []
    seen_ids = set()

    for ticket in tickets:
        if not isinstance(ticket, dict):
            continue

        ticket_id = ticket.get("ticket_id")

        if ticket_id in seen_ids:
            continue

        seen_ids.add(ticket_id)

        query = ticket.get("query")

        if not isinstance(query, str) or not query.strip():
            continue

        query = remove_html_tags(query)
        query = re.sub(r"\s+", " ", query).strip()

        if not query:
            continue

        record = ticket.copy()
        record["query"] = query
        cleaned.append(record)

    return cleaned


def stem_word(word: str) -> str:
    """Apply simple suffix-based stemming for the optional bonus."""

    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"

    if len(word) > 5 and word.endswith("ing"):
        stem = word[:-3]

        if len(stem) > 2 and stem[-1] == stem[-2]:
            stem = stem[:-1]

        return stem

    if len(word) > 4 and word.endswith("ed"):
        stem = word[:-2]

        if len(stem) > 2 and stem[-1] == stem[-2]:
            stem = stem[:-1]

        return stem

    if (
        len(word) > 3
        and word.endswith("s")
        and not word.endswith(("ss", "us", "is"))
    ):
        return word[:-1]

    return word


def preprocess_text(text: str) -> list[str]:
    """Lowercase, tokenize, remove stop words and apply stemming."""

    text = text.lower()

    # Keep Unicode letters and numbers, but remove punctuation.
    words = re.findall(r"[^\W_]+", text, flags=re.UNICODE)

    filtered_words = [
        word for word in words
        if word not in STOP_WORDS
    ]

    return [stem_word(word) for word in filtered_words]


def analyze_tickets(
    cleaned_tickets: list[dict[str, Any]]
) -> dict[str, Any]:
    """Calculate statistics and save cleaned tokenized records."""

    category_counts = Counter(
        ticket.get("category", "Unknown")
        for ticket in cleaned_tickets
    )

    keyword_counts = Counter()
    tokenized_records = []

    for ticket in cleaned_tickets:
        tokens = preprocess_text(ticket["query"])

        keyword_counts.update(tokens)

        record = ticket.copy()
        record["tokens"] = tokens
        tokenized_records.append(record)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT_PATH.write_text(
        json.dumps(
            tokenized_records,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    top_keywords = keyword_counts.most_common(5)

    print("\nValid tickets per category:")

    for category, count in sorted(category_counts.items()):
        print(f"{category}: {count}")

    print("\nTop 5 keywords:")

    for word, count in top_keywords:
        print(f"{word}: {count}")

    print(f"\nTotal valid tickets: {len(cleaned_tickets)}")
    print(f"Saved output to: {OUTPUT_PATH}")

    return {
        "category_counts": dict(category_counts),
        "top_keywords": top_keywords,
        "tokenized_records": tokenized_records
    }


def main() -> None:
    """Load tickets, clean them and generate statistics."""

    with INPUT_PATH.open("r", encoding="utf-8") as file:
        tickets = json.load(file)

    cleaned = clean_tickets(tickets)
    analyze_tickets(cleaned)


if __name__ == "__main__":
    main()
