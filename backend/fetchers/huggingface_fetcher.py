"""Fetch daily papers from Hugging Face."""

import logging
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

API_URL = "https://huggingface.co/api/daily_papers"
DELAY_BETWEEN_PAGES = 1.5


def fetch_huggingface_papers() -> list[dict[str, Any]]:
    """Fetch papers from the Hugging Face daily papers API."""
    all_papers: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": "AI-Daily-Digest/1.0 (research aggregator)",
        "Accept": "application/json",
    })

    page = 0
    while True:
        params: dict[str, Any] = {}
        if page > 0:
            params["page"] = page
            time.sleep(DELAY_BETWEEN_PAGES)

        logger.info("Fetching Hugging Face daily papers page=%d", page)

        try:
            resp = session.get(API_URL, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException:
            logger.exception("Failed to fetch Hugging Face papers page=%d", page)
            return all_papers
        except ValueError:
            logger.exception("Invalid JSON from Hugging Face page=%d", page)
            return all_papers

        if not data:
            logger.info("No more papers from Hugging Face at page=%d", page)
            break

        items = data if isinstance(data, list) else data.get("papers", data.get("results", []))
        if not items:
            break

        for item in items:
            paper = item.get("paper", item)
            paper_id = paper.get("id", paper.get("paperId", ""))

            authors_raw = paper.get("authors", [])
            if isinstance(authors_raw, list):
                authors = [
                    a.get("name", a.get("user", {}).get("fullname", str(a)))
                    if isinstance(a, dict) else str(a)
                    for a in authors_raw
                ]
            else:
                authors = []

            arxiv_id = paper.get("id", "")
            url = paper.get("url", "")
            if not url and arxiv_id:
                url = f"https://arxiv.org/abs/{arxiv_id}"

            all_papers.append({
                "id": paper_id,
                "title": paper.get("title", "").strip(),
                "authors": authors,
                "abstract": paper.get("summary", paper.get("abstract", "")).strip(),
                "url": url,
                "source": "Hugging Face",
                "upvotes": item.get("numUpvotes", item.get("upvotes", 0)),
                "published_date": paper.get("publishedAt", item.get("publishedAt", "")),
            })

        if not isinstance(data, list) and "next" not in str(data):
            break
        if isinstance(data, list) and len(data) < 20:
            break

        page += 1
        if page > 10:
            logger.warning("Stopping pagination at page=%d as safety limit", page)
            break

    logger.info("Total Hugging Face papers fetched: %d", len(all_papers))
    return all_papers


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    papers = fetch_huggingface_papers()
    print(f"\n{'='*60}")
    print(f"Fetched {len(papers)} Hugging Face papers")
    print(f"{'='*60}")
    for p in papers[:5]:
        print(f"  [{p.get('upvotes', 0)} upvotes] {p['title'][:80]}")
        print(f"    URL: {p['url']}")
        print()
