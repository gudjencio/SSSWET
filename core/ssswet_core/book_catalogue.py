"""Book and edition discovery through the Open Library Search API.

This provider returns bibliographic discovery leads only. It does not imply
that a book is available in full text, peer reviewed, reliable, or scientifically
valid. Work records and editions are kept distinguishable in the returned IDs.
"""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .providers import ProviderResult


class OpenLibraryBookProvider:
    """Discover books, textbooks, reference works and editions by topic."""

    name = "open-library-book-search"
    endpoint = "https://openlibrary.org/search.json"

    def __init__(self, max_results: int = 8, timeout: float = 12.0):
        self.max_results = max(1, min(int(max_results), 20))
        self.timeout = max(2.0, min(float(timeout), 30.0))

    def investigate(self, objective: str, strategy: str = "bibliographic") -> ProviderResult:
        query = str(objective or "").strip()
        if not query:
            return ProviderResult("The book-search objective is empty.", uncertainty=1.0)

        params = {
            "q": query,
            "limit": self.max_results,
            "fields": "key,title,author_name,first_publish_year,edition_count,isbn,publisher,language,subject",
        }
        request = Request(
            self.endpoint + "?" + urlencode(params),
            headers={
                "Accept": "application/json",
                "User-Agent": "SSSWET/1.0 (bibliographic book discovery)",
            },
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError, UnicodeError, ValueError) as exc:
            return ProviderResult(
                f"Open Library book search unavailable: {type(exc).__name__}. No result was inferred.",
                uncertainty=1.0,
            )

        docs = payload.get("docs", []) if isinstance(payload, dict) else []
        evidence: list[str] = []
        source_ids: list[str] = []
        for item in docs[: self.max_results]:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            key = str(item.get("key") or "").strip()
            if not title or not key.startswith("/works/"):
                continue

            authors = item.get("author_name") or []
            publishers = item.get("publisher") or []
            languages = item.get("language") or []
            subjects = item.get("subject") or []
            isbn_values = item.get("isbn") or []
            year = item.get("first_publish_year") or "date unavailable"
            editions = item.get("edition_count") or 0
            work_url = "https://openlibrary.org" + key
            source_ids.append("openlibrary:" + key.removeprefix("/"))
            evidence.append(
                f"{title} | Authors: {', '.join(map(str, authors[:5])) or 'not listed'}"
                f" | First publication: {year} | Editions: {editions}"
                f" | Publishers: {', '.join(map(str, publishers[:3])) or 'not listed'}"
                f" | Languages: {', '.join(map(str, languages[:8])) or 'not listed'}"
                f" | ISBNs: {', '.join(map(str, isbn_values[:5])) or 'not listed'}"
                f" | Subjects: {', '.join(map(str, subjects[:8])) or 'not listed'}"
                f" | Work record: {work_url}"
            )

        if not evidence:
            return ProviderResult(
                "Open Library returned no usable book records for this query.",
                uncertainty=1.0,
            )
        return ProviderResult(
            summary=(
                f"Open Library returned {len(evidence)} book/work record(s). "
                "Records may represent works with multiple editions; verify the exact edition, "
                "publisher, date, language and ISBN before citing. Discovery metadata is not "
                "proof of availability, peer review, reliability or scientific validity."
            ),
            evidence=tuple(evidence),
            uncertainty=1.0,
            source_ids=tuple(source_ids),
        )
