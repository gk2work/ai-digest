"""Fetch hot posts from AI/ML-related subreddits."""

import logging
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

SUBREDDITS = ["MachineLearning", "LocalLLaMA", "artificial", "LangChain", "Rag"]
POSTS_PER_SUBREDDIT = 15
DELAY_BETWEEN_REQUESTS = 2

USER_AGENT = "AI-Daily-Digest/1.0 (research aggregator; compatible)"


def fetch_reddit_posts() -> list[dict[str, Any]]:
    """Fetch hot posts from AI/ML subreddits via the JSON API."""
    all_posts: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    })

    for i, subreddit in enumerate(SUBREDDITS):
        if i > 0:
            time.sleep(DELAY_BETWEEN_REQUESTS)

        url = f"https://reddit.com/r/{subreddit}/hot.json"
        params = {"limit": POSTS_PER_SUBREDDIT, "raw_json": 1}

        logger.info("Fetching Reddit r/%s", subreddit)

        try:
            resp = session.get(url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException:
            logger.exception("Failed to fetch Reddit r/%s", subreddit)
            continue
        except ValueError:
            logger.exception("Invalid JSON from Reddit r/%s", subreddit)
            continue

        posts = data.get("data", {}).get("children", [])
        for post_wrapper in posts:
            post = post_wrapper.get("data", {})
            if post.get("stickied"):
                continue

            all_posts.append({
                "id": post.get("id", ""),
                "title": post.get("title", "").strip(),
                "url": post.get("url", ""),
                "score": post.get("score", 0),
                "num_comments": post.get("num_comments", 0),
                "subreddit": subreddit,
                "author": post.get("author", "[deleted]"),
                "source": "Reddit",
                "created_utc": post.get("created_utc", 0),
            })

        logger.info("Fetched %d posts from r/%s", len(posts), subreddit)

    logger.info("Total Reddit posts fetched: %d", len(all_posts))
    return all_posts


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    posts = fetch_reddit_posts()
    print(f"\n{'='*60}")
    print(f"Fetched {len(posts)} Reddit posts")
    print(f"{'='*60}")
    for p in posts[:10]:
        print(f"  [r/{p['subreddit']}] {p['title'][:80]}")
        print(f"    Score: {p['score']}  Comments: {p['num_comments']}  Author: {p['author']}")
        print()
