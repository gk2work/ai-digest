"""Scrape GitHub trending repositories for AI/ML topics."""

import hashlib
import logging
import re
import time
from typing import Any

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

TRENDING_URLS = [
    "https://github.com/trending?since=daily&spoken_language_code=en",
    "https://github.com/trending/python?since=daily",
    "https://github.com/trending/jupyter-notebook?since=daily",
]

AI_TOPICS = ["llm", "machine-learning", "ai-agents", "computer-vision", "diffusion", "rag", "retrieval-augmented-generation", "vector-database"]
DELAY_BETWEEN_REQUESTS = 1.5
MAX_RETRIES = 2
RETRY_DELAY = 2

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def _parse_star_count(text: str) -> int:
    """Parse star count strings like '1,234' or '1.2k'."""
    text = text.strip().replace(",", "")
    if not text:
        return 0
    if text.lower().endswith("k"):
        try:
            return int(float(text[:-1]) * 1000)
        except ValueError:
            return 0
    try:
        return int(text)
    except ValueError:
        return 0


def _parse_trending_page(html: str) -> list[dict[str, Any]]:
    """Extract repository info from a GitHub trending page."""
    soup = BeautifulSoup(html, "html.parser")
    repos: list[dict[str, Any]] = []

    for article in soup.select("article.Box-row"):
        h2 = article.select_one("h2 a")
        if not h2:
            continue

        href = h2.get("href", "").strip()
        if not href:
            continue

        full_name = href.lstrip("/")
        parts = full_name.split("/")
        if len(parts) < 2:
            continue
        name = parts[-1]

        desc_p = article.select_one("p")
        description = desc_p.get_text(strip=True) if desc_p else ""

        total_stars_el = article.select_one("a[href$='/stargazers']")
        total_stars = _parse_star_count(total_stars_el.get_text()) if total_stars_el else 0

        today_stars = 0
        today_el = article.select_one("span.d-inline-block.float-sm-right")
        if today_el:
            match = re.search(r"([\d,]+)", today_el.get_text())
            if match:
                today_stars = _parse_star_count(match.group(1))

        lang_span = article.select_one("[itemprop='programmingLanguage']")
        language = lang_span.get_text(strip=True) if lang_span else ""

        repos.append({
            "id": hashlib.sha256(full_name.encode()).hexdigest()[:16],
            "name": name,
            "full_name": full_name,
            "description": description,
            "url": f"https://github.com/{full_name}",
            "stars": total_stars,
            "today_stars": today_stars,
            "language": language,
            "source": "GitHub Trending",
        })

    return repos


def _fetch_url(session: requests.Session, url: str) -> str | None:
    """Fetch a URL with retry logic."""
    for attempt in range(MAX_RETRIES):
        try:
            resp = session.get(url, timeout=30)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException:
            logger.warning("Attempt %d/%d failed for url=%s", attempt + 1, MAX_RETRIES, url)
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
    logger.error("All retries exhausted for url=%s", url)
    return None


def fetch_github_trending() -> list[dict[str, Any]]:
    """Fetch trending GitHub repositories relevant to AI/ML."""
    seen_names: set[str] = set()
    all_repos: list[dict[str, Any]] = []

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html"})

    urls = list(TRENDING_URLS)
    for topic in AI_TOPICS:
        urls.append(f"https://github.com/topics/{topic}?o=desc&s=updated")

    for i, url in enumerate(urls):
        if i > 0:
            time.sleep(DELAY_BETWEEN_REQUESTS)

        logger.info("Fetching GitHub trending url=%s", url)
        html = _fetch_url(session, url)
        if html is None:
            continue

        repos = _parse_trending_page(html)
        for repo in repos:
            if repo["full_name"] not in seen_names:
                seen_names.add(repo["full_name"])
                all_repos.append(repo)

        logger.info("Parsed %d repos from url=%s (total unique: %d)", len(repos), url, len(all_repos))

    logger.info("Total GitHub trending repos fetched: %d", len(all_repos))
    return all_repos


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    repos = fetch_github_trending()
    print(f"\n{'='*60}")
    print(f"Fetched {len(repos)} GitHub trending repos")
    print(f"{'='*60}")
    for r in repos[:10]:
        print(f"  {r['full_name']} ({r['language'] or 'N/A'}) - {r['stars']} stars (+{r['today_stars']} today)")
        print(f"    {r['description'][:80]}")
        print()
