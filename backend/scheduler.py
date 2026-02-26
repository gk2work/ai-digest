"""Pipeline scheduler — runs all fetchers, processes, and generates reports at 8PM IST."""

import json
import logging
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).resolve().parent))

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
ARCHIVE_PATH = OUTPUT_DIR / "archive.json"


def _load_archive() -> dict[str, Any]:
    """Load the cumulative archive from disk."""
    if ARCHIVE_PATH.exists():
        try:
            with open(ARCHIVE_PATH) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Failed to load archive: %s", e)
    return {"last_updated": None, "papers": [], "repos": [], "news": []}


def _merge_items(existing: list[dict], new_items: list[dict]) -> list[dict]:
    """Merge new items into the existing list, deduplicating by url or title."""
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    merged: list[dict] = []

    for item in existing:
        url = item.get("url", "")
        title = item.get("title", item.get("name", "")).strip().lower()
        if url:
            seen_urls.add(url)
        if title:
            seen_titles.add(title)
        merged.append(item)

    added = 0
    for item in new_items:
        url = item.get("url", "")
        title = item.get("title", item.get("name", "")).strip().lower()
        if url and url in seen_urls:
            continue
        if title and title in seen_titles:
            continue
        if url:
            seen_urls.add(url)
        if title:
            seen_titles.add(title)
        merged.append(item)
        added += 1

    return merged


def _save_archive(papers: list[dict], repos: list[dict], news: list[dict]) -> None:
    """Merge new data into the cumulative archive and save."""
    archive = _load_archive()

    archive["papers"] = _merge_items(archive.get("papers", []), papers)
    archive["repos"] = _merge_items(archive.get("repos", []), repos)
    archive["news"] = _merge_items(archive.get("news", []), news)
    archive["last_updated"] = datetime.now(timezone.utc).isoformat()
    archive["stats"] = {
        "papers": len(archive["papers"]),
        "repos": len(archive["repos"]),
        "news": len(archive["news"]),
    }

    with open(ARCHIVE_PATH, "w") as f:
        json.dump(archive, f, indent=2, default=str)

    logger.info(
        "Archive updated — papers: %d, repos: %d, news: %d",
        len(archive["papers"]), len(archive["repos"]), len(archive["news"]),
    )


def run_pipeline() -> dict[str, Any]:
    """Execute the full digest pipeline.

    1. Run all fetchers in parallel
    2. Deduplicate
    3. Classify topics
    4. Generate reports
    5. Merge into cumulative archive
    6. Push to GitHub archive
    7. Send Telegram notification
    """
    from fetchers.arxiv_fetcher import fetch_arxiv_papers
    from fetchers.blog_fetcher import fetch_blog_posts
    from fetchers.github_fetcher import fetch_github_trending
    from fetchers.huggingface_fetcher import fetch_huggingface_papers
    from fetchers.pwc_fetcher import fetch_pwc_papers
    from fetchers.reddit_fetcher import fetch_reddit_posts
    from notifiers.github_archiver import push_to_github
    from notifiers.telegram import send_telegram_notification
    from processors.classifier import classify_items
    from processors.deduplicator import deduplicate
    from report_generator import generate_html_report, generate_json_report

    start_time = time.time()
    logger.info("=" * 60)
    logger.info("Starting AI Daily Digest pipeline")
    logger.info("=" * 60)

    papers: list[dict] = []
    repos: list[dict] = []
    news: list[dict] = []

    fetcher_tasks = {
        "arxiv": fetch_arxiv_papers,
        "huggingface": fetch_huggingface_papers,
        "pwc": fetch_pwc_papers,
        "github": fetch_github_trending,
        "reddit": fetch_reddit_posts,
        "blogs": fetch_blog_posts,
    }

    results: dict[str, list] = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_name = {executor.submit(fn): name for name, fn in fetcher_tasks.items()}
        for future in as_completed(future_to_name):
            name = future_to_name[future]
            try:
                result = future.result(timeout=120)
                results[name] = result
                logger.info("Fetcher [%s] returned %d items", name, len(result))
            except Exception as e:
                logger.error("Fetcher [%s] failed: %s", name, e)
                results[name] = []

    papers.extend(results.get("arxiv", []))
    papers.extend(results.get("huggingface", []))
    papers.extend(results.get("pwc", []))
    repos.extend(results.get("github", []))
    news.extend(results.get("reddit", []))
    news.extend(results.get("blogs", []))

    logger.info("Raw totals — papers: %d, repos: %d, news: %d", len(papers), len(repos), len(news))

    papers = deduplicate(papers)
    news = deduplicate(news)
    logger.info("After dedup — papers: %d, news: %d", len(papers), len(news))

    papers = classify_items(papers)
    news = classify_items(news)

    json_path = generate_json_report(papers, repos, news)
    html_path = generate_html_report(papers, repos, news)

    _save_archive(papers, repos, news)

    push_to_github(str(json_path) if json_path else None, str(html_path) if html_path else None)

    topic_counts: dict[str, int] = {}
    for item in papers + news:
        t = item.get("topic", "ML Research")
        topic_counts[t] = topic_counts.get(t, 0) + 1

    telegram_data = {
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "stats": {"papers": len(papers), "repos": len(repos), "news": len(news)},
        "topic_counts": topic_counts,
        "papers": papers,
        "repos": repos,
        "news": news,
    }
    send_telegram_notification(telegram_data)

    elapsed = time.time() - start_time
    stats = {
        "papers": len(papers),
        "repos": len(repos),
        "news": len(news),
        "elapsed_seconds": round(elapsed, 1),
        "json_report": str(json_path),
        "html_report": str(html_path),
        "archive": str(ARCHIVE_PATH),
    }
    logger.info("Pipeline complete in %.1fs — %s", elapsed, json.dumps(stats))
    return stats


def start_scheduler() -> None:
    """Start the APScheduler cron job for 8PM IST (14:30 UTC)."""
    from apscheduler.schedulers.blocking import BlockingScheduler

    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_pipeline,
        "cron",
        hour=20,
        minute=0,
        timezone="Asia/Kolkata",
        id="daily_digest",
        name="AI Daily Digest Pipeline",
        misfire_grace_time=3600,
    )
    logger.info("Scheduler started — next run at 8:00 PM IST")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    if "--now" in sys.argv:
        logger.info("Running pipeline immediately (--now flag)")
        result = run_pipeline()
        print(json.dumps(result, indent=2))
    else:
        start_scheduler()
