
# AI Intern — Pre-Hiring Take-Home Assignment

A Python-based implementation of data cleaning, basic NLP preprocessing, REST API integration, error handling, and AI/RAG safety concepts.

This project processes noisy internal helpdesk tickets and retrieves sample documents from a public REST API. It also includes automated tests to verify the main functionality and error-handling behavior.

## Project Structure

```text
ai_intern_takehome/
│
├── data/
│   ├── support_tickets.json
│   └── cleaned_tickets.json
│
├── tests/
│   └── test_tasks.py
│
├── task1_nlp_cleaner.py
├── task2_api_client.py
├── ANSWERS.md
├── requirements.txt
├── README.md
└── .gitignore
```

## Technologies Used

- Python 3
- Requests
- Regular Expressions (re)
- JSON
- Collections (Counter)
- Logging
- Unittest

## Requirements

- Python 3.9 or later
- pip
- Internet connection for live API retrieval

The API client also supports offline execution through fallback documents.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/gunikatulsyan/ai-intern-takehome.git
cd ai-intern-takehome
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Part 1: Python Data Cleaning and Basic NLP

File: `task1_nlp_cleaner.py`

The script processes the sample helpdesk ticket dataset.

### Features

- Removes duplicate tickets using `ticket_id`, keeping the first occurrence.
- Filters out null, empty, whitespace-only, and non-string queries.
- Removes HTML tags and decodes HTML entities.
- Normalizes unnecessary whitespace.
- Converts text to lowercase.
- Removes punctuation and special characters.
- Tokenizes text into individual words.
- Removes common English stop words.
- Applies simple suffix-based stemming as an optional bonus.
- Calculates ticket counts by category.
- Identifies the five most frequent keywords.

### Output

The cleaned and tokenized records are saved to:

`data/cleaned_tickets.json`

### Run

```bash
python task1_nlp_cleaner.py
```

## Part 2: Public API Integration

File: `task2_api_client.py`

API endpoint:

https://jsonplaceholder.typicode.com/posts

The script retrieves and processes the first five posts.

### Features

- Sends HTTP GET requests using the Requests library.
- Uses a 10-second request timeout.
- Checks HTTP response status codes.
- Validates API response structure and required fields.
- Extracts document ID, title, content, and word count.
- Uses Python logging to report request activity.
- Handles connection errors, timeout errors, HTTP errors, and malformed responses.
- Returns two mock documents if the API request fails.

### Run

```bash
python task2_api_client.py
```

## Automated Testing

The project uses Python's built-in `unittest` framework.

The test suite checks:

**NLP tests**
- Duplicate removal and invalid ticket filtering.
- HTML-only query removal.
- Stop-word and punctuation removal.
- Optional stemming functionality.
- Unicode tokenization.

**API tests**
- Successful API response and first-five-post extraction.
- Connection failure fallback.
- Timeout fallback.
- HTTP error fallback.
- Invalid JSON structure handling.
- Missing or invalid API fields.

### Run all tests

```bash
python -m unittest discover -s tests -v
```

The current test suite contains 12 test cases.

## Part 3: Prompt Engineering, RAG and AI Safety

File: `ANSWERS.md`

This document contains responses to:

- HR FAQ prompt engineering and hallucination prevention.
- Temperature and top-p sampling.
- RAG document chunking and chunk overlap.
- Prompt injection attacks and defensive measures.

## Design Decisions and Assumptions

1. Duplicate tickets are identified using `ticket_id`. The first occurrence is retained, even if its query is invalid.
2. Queries that are missing, non-string, empty, whitespace-only, or contain only HTML tags are discarded.
3. HTML tags are removed before tokenization.
4. Unicode letters and digits are retained during tokenization.
5. Stop words are managed through a predefined Python set.
6. A lightweight suffix-based stemmer is used for the optional stemming bonus. It is not a full linguistic stemming algorithm.
7. The API client processes at most five posts.
8. If the API request or response processing fails, two predefined fallback documents are returned.

## Challenges and Learnings

- Handling duplicate records and invalid JSON fields.
- Cleaning HTML-containing text without leaving unnecessary whitespace.
- Implementing basic NLP preprocessing using regular expressions.
- Understanding API timeouts, HTTP errors, and connection failures.
- Designing fallback behavior to prevent downstream failures.
- Writing automated tests using mocks to simulate API errors.
- Understanding prompt grounding, RAG chunking, and prompt injection risks.

## Future Improvements

- Use a more advanced NLP stemmer such as the Porter Stemmer.
- Add more comprehensive language preprocessing.
- Store processed documents in a database.
- Extend the API client with retry logic and additional validation.
- Integrate a vector database for semantic search in a future RAG implementation.

## GitHub Submission

```bash
git init
git add .
git commit -m "Complete AI intern take-home assignment"
git branch -M main
git remote add origin https://github.com/gunikatulsyan/ai-intern-takehome.git
git push -u origin main
```

Make sure `.venv/`, Python cache files, API keys, and other secrets are excluded from version control.
