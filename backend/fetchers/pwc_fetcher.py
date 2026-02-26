"""Fetch recent papers from Papers With Code API."""

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any

import requests

logger = logging.getLogger(__name__)

API_URL = "https://paperswithcode.com/api/v1/papers/"
DELAY_BETWEEN_PAGES = 1.5
MAX_PAGES = 5


def fetch_pwc_papers() -> list[dict[str, Any]]:
    """Fetch recent papers from Papers With Code."""
    all_papers: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": "AI-Daily-Digest/1.0 (research aggregator)",
        "Accept": "application/json",
    })

    since_date = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")
    page = 1

    while page <= MAX_PAGES:
        if page > 1:
            time.sleep(DELAY_BETWEEN_PAGES)

        params: dict[str, Any] = {
            "ordering": "-published",
            "page": page,
            "items_per_page": 50,
        }

        logger.info("Fetching Papers With Code page=%d since=%s", page, since_date)

        try:
            resp = session.get(API_URL, params=params, timeout=30)
            resp.raise_for_status()
            content_type = resp.headers.get("content-type", "")
            if "json" not in content_type or not resp.text.strip():
                logger.warning("PwC returned non-JSON response (content-type=%s) page=%d", content_type, page)
                return all_papers
            data = resp.json()
        except requests.RequestException:
            logger.exception("Failed to fetch PwC papers page=%d", page)
            return all_papers
        except ValueError:
            logger.exception("Invalid JSON from PwC page=%d", page)
            return all_papers

        results = data.get("results", [])
        if not results:
            break

        for paper in results:
            paper_id = paper.get("id", paper.get("paper_url", ""))
            url = paper.get("paper_url", "")
            if url and not url.startswith("http"):
                url = f"https://paperswithcode.com{url}"

            arxiv_id = paper.get("arxiv_id", "")
            if not url and arxiv_id:
                url = f"https://arxiv.org/abs/{arxiv_id}"

            authors_raw = paper.get("authors", [])
            if isinstance(authors_raw, list):
                authors = [str(a) for a in authors_raw]
            elif isinstance(authors_raw, str):
                authors = [a.strip() for a in authors_raw.split(",") if a.strip()]
            else:
                authors = []

            all_papers.append({
                "id": paper_id or arxiv_id,
                "title": paper.get("title", "").strip(),
                "authors": authors,
                "abstract": paper.get("abstract", "").strip(),
                "url": url,
                "source": "Papers With Code",
                "published_date": paper.get("published", ""),
            })

        next_url = data.get("next")
        if not next_url:
            break
        page += 1

    logger.info("Total PwC papers fetched: %d", len(all_papers))
    return all_papers


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    papers = fetch_pwc_papers()
    print(f"\n{'='*60}")
    print(f"Fetched {len(papers)} Papers With Code papers")
    print(f"{'='*60}")
    for p in papers[:5]:
        print(f"  {p['title'][:80]}")
        print(f"    URL: {p['url']}")
        print()
