import json
from unittest.mock import patch

from ssswet_core.book_catalogue import OpenLibraryBookProvider


class _Response:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def test_open_library_provider_returns_book_and_edition_metadata():
    payload = {"docs": [{
        "key": "/works/OL123W",
        "title": "Foundations of Physics",
        "author_name": ["A. Researcher"],
        "first_publish_year": 2020,
        "edition_count": 4,
        "isbn": ["9780000000000"],
        "publisher": ["Academic Press"],
        "language": ["eng"],
        "subject": ["physics", "textbooks"],
    }]}
    with patch("ssswet_core.book_catalogue.urlopen", return_value=_Response(payload)):
        result = OpenLibraryBookProvider().investigate("physics textbooks")

    assert result.source_ids == ("openlibrary:works/OL123W",)
    assert "Editions: 4" in result.evidence[0]
    assert "ISBNs: 9780000000000" in result.evidence[0]
    assert "not proof" in result.summary


def test_open_library_provider_rejects_empty_query_without_network():
    with patch("ssswet_core.book_catalogue.urlopen") as mocked:
        result = OpenLibraryBookProvider().investigate("   ")
    mocked.assert_not_called()
    assert result.uncertainty == 1.0
    assert "empty" in result.summary


def test_open_library_provider_ignores_malformed_records():
    payload = {"docs": [
        {"title": "No stable work key"},
        {"key": "/works/OL456W", "title": "Valid book"},
    ]}
    with patch("ssswet_core.book_catalogue.urlopen", return_value=_Response(payload)):
        result = OpenLibraryBookProvider().investigate("valid book")
    assert len(result.evidence) == 1
    assert result.source_ids == ("openlibrary:works/OL456W",)
