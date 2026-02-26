"""Fetch recent AI papers from ArXiv RSS feeds."""

import hashlib
import logging
import time
from typing import Any

import feedparser
import requests

logger = logging.getLogger(__name__)

CATEGORIES = ["cs.AI", "cs.LG", "cs.CL", "cs.CV", "cs.IR"]
BASE_URL = "https://arxiv.org/rss/{category}"
DELAY_BETWEEN_REQUESTS = 3


def fetch_arxiv_papers() -> list[dict[str, Any]]:
    """Fetch papers from ArXiv RSS feeds across AI-related categories."""
    all_papers: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": "AI-Daily-Digest/1.0 (research aggregator)"
    })

    for i, category in enumerate(CATEGORIES):
        if i > 0:
            time.sleep(DELAY_BETWEEN_REQUESTS)

        url = BASE_URL.format(category=category)
        logger.info("Fetching ArXiv RSS for category=%s url=%s", category, url)

        try:
            resp = session.get(url, timeout=30)
            resp.raise_for_status()
        except requests.RequestException:
            logger.exception("Failed to fetch ArXiv category=%s", category)
            continue

        feed = feedparser.parse(resp.text)
        if feed.bozo and not feed.entries:
            logger.warning("Malformed feed for category=%s: %s", category, feed.bozo_exception)
            continue

        for entry in feed.entries:
            paper_url = entry.get("link", "")
            paper_id = entry.get("id", "") or paper_url
            if not paper_id:
                paper_id = hashlib.sha256(entry.get("title", "").encode()).hexdigest()[:16]

            authors_raw = entry.get("author", entry.get("authors", ""))
            if isinstance(authors_raw, list):
                authors = [a.get("name", str(a)) for a in authors_raw]
            elif isinstance(authors_raw, str):
                authors = [a.strip() for a in authors_raw.split(",") if a.strip()]
            else:
                authors = []

            all_papers.append({
                "id": paper_id,
                "title": entry.get("title", "").strip(),
                "authors": authors,
                "abstract": entry.get("summary", "").strip(),
                "url": paper_url,
                "source": "ArXiv",
                "category": category,
                "published_date": entry.get("published", entry.get("updated", "")),
            })

        logger.info("Fetched %d papers from ArXiv category=%s", len(feed.entries), category)

    logger.info("Total ArXiv papers fetched: %d", len(all_papers))
    return all_papers


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    papers = fetch_arxiv_papers()
    print(f"\n{'='*60}")
    print(f"Fetched {len(papers)} ArXiv papers")
    print(f"{'='*60}")
    for p in papers[:5]:
        print(f"  [{p['category']}] {p['title'][:80]}")
        print(f"    URL: {p['url']}")
        print()
