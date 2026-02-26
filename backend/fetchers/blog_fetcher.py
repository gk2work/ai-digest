"""Fetch posts from AI company and research blog RSS feeds."""

import hashlib
import logging
import time
from typing import Any

import feedparser
import requests

logger = logging.getLogger(__name__)

BLOG_FEEDS: list[dict[str, str]] = [
    {"name": "OpenAI Blog", "url": "https://openai.com/blog/rss.xml"},
    {"name": "Google AI Blog", "url": "https://blog.google/technology/ai/rss/"},
    {"name": "Meta Developers Blog", "url": "https://developers.facebook.com/blog/feed"},
    {"name": "Microsoft Research", "url": "https://www.microsoft.com/en-us/research/feed/"},
    {"name": "Hugging Face Blog", "url": "https://huggingface.co/blog/feed.xml"},
    {"name": "MIT News AI", "url": "https://news.mit.edu/rss/topic/artificial-intelligence2"},
]

DELAY_BETWEEN_FEEDS = 1


def fetch_blog_posts() -> list[dict[str, Any]]:
    """Fetch recent posts from AI blog RSS feeds."""
    all_posts: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": "AI-Daily-Digest/1.0 (research aggregator)",
        "Accept": "application/rss+xml, application/xml, text/xml, */*",
    })

    for i, blog in enumerate(BLOG_FEEDS):
        if i > 0:
            time.sleep(DELAY_BETWEEN_FEEDS)

        blog_name = blog["name"]
        feed_url = blog["url"]
        logger.info("Fetching blog feed name=%s url=%s", blog_name, feed_url)

        try:
            resp = session.get(feed_url, timeout=30)
            resp.raise_for_status()
        except requests.RequestException:
            logger.exception("Failed to fetch blog feed name=%s", blog_name)
            continue

        feed = feedparser.parse(resp.text)
        if feed.bozo and not feed.entries:
            logger.warning("Malformed feed for name=%s: %s", blog_name, feed.bozo_exception)
            continue

        count = 0
        for entry in feed.entries:
            entry_url = entry.get("link", "")
            entry_id = entry.get("id", "") or entry_url
            if not entry_id:
                entry_id = hashlib.sha256(entry.get("title", "").encode()).hexdigest()[:16]

            summary = entry.get("summary", entry.get("description", "")).strip()
            if len(summary) > 1000:
                summary = summary[:997] + "..."

            all_posts.append({
                "id": entry_id,
                "title": entry.get("title", "").strip(),
                "summary": summary,
                "url": entry_url,
                "source": blog_name,
                "published_date": entry.get("published", entry.get("updated", "")),
            })
            count += 1

        logger.info("Fetched %d posts from name=%s", count, blog_name)

    logger.info("Total blog posts fetched: %d", len(all_posts))
    return all_posts


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    posts = fetch_blog_posts()
    print(f"\n{'='*60}")
    print(f"Fetched {len(posts)} blog posts")
    print(f"{'='*60}")
    for p in posts[:10]:
        print(f"  [{p['source']}] {p['title'][:80]}")
        print(f"    URL: {p['url']}")
        print()
