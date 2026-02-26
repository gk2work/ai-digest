"""Send rich AI Daily Digest notifications via Telegram Bot API."""

import logging
import os
from collections import Counter

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"
MAX_MESSAGE_LENGTH = 4000


def _send_message(bot_token: str, chat_id: str, text: str) -> bool:
    """Send a single Telegram message. Returns True on success."""
    url = TELEGRAM_API_URL.format(token=bot_token)
    try:
        resp = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
        resp.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Failed to send Telegram message: %s", exc)
        return False


def _truncate(text: str, max_len: int = 120) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."


def _topic_emoji(topic: str) -> str:
    return {
        "LLMs": "🤖",
        "Computer Vision": "👁",
        "AI Agents": "🧠",
        "Products": "🚀",
        "RAG": "🔍",
        "ML Research": "📊",
    }.get(topic, "📌")


def _format_header(digest: dict) -> str:
    """Format the summary header message."""
    date_str = digest.get("date", "today")
    stats = digest.get("stats", {})
    topic_counts = digest.get("topic_counts", {})

    lines = [
        f"🤖 <b>AI Daily Digest — {date_str}</b>",
        "",
        "📈 <b>Today's Numbers</b>",
        f"  📄 Papers: <b>{stats.get('papers', 0)}</b>",
        f"  ⭐ Repos: <b>{stats.get('repos', 0)}</b>",
        f"  📰 News: <b>{stats.get('news', 0)}</b>",
    ]

    if topic_counts:
        lines.append("")
        lines.append("🏷 <b>By Topic</b>")
        for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
            emoji = _topic_emoji(topic)
            lines.append(f"  {emoji} {topic}: {count}")

    return "\n".join(lines)


def _format_papers_message(papers: list[dict], limit: int = 10) -> str:
    """Format top papers section."""
    if not papers:
        return ""
    lines = ["", "📄 <b>Top Papers</b>", ""]
    for i, p in enumerate(papers[:limit], 1):
        title = _truncate(p.get("title", "Untitled"), 100)
        url = p.get("url", "")
        topic = p.get("topic", "")
        emoji = _topic_emoji(topic)
        abstract = _truncate(p.get("abstract", ""), 150)

        if url:
            lines.append(f"<b>{i}.</b> {emoji} <a href=\"{url}\">{title}</a>")
        else:
            lines.append(f"<b>{i}.</b> {emoji} {title}")
        if topic:
            lines.append(f"   <i>[{topic}]</i>")
        if abstract:
            lines.append(f"   {abstract}")
        lines.append("")
    return "\n".join(lines)


def _format_repos_message(repos: list[dict], limit: int = 5) -> str:
    """Format top repos section."""
    if not repos:
        return ""
    lines = ["", "⭐ <b>Trending GitHub Repos</b>", ""]
    for i, r in enumerate(repos[:limit], 1):
        name = r.get("full_name", r.get("name", "unknown"))
        url = r.get("url", "")
        desc = _truncate(r.get("description", ""), 120)
        stars = r.get("stars", 0)
        today = r.get("today_stars", 0)
        lang = r.get("language", "")

        if url:
            lines.append(f"<b>{i}.</b> <a href=\"{url}\">{name}</a>")
        else:
            lines.append(f"<b>{i}.</b> {name}")
        meta = f"   ⭐ {stars:,}"
        if today:
            meta += f" (+{today} today)"
        if lang:
            meta += f" • {lang}"
        lines.append(meta)
        if desc:
            lines.append(f"   {desc}")
        lines.append("")
    return "\n".join(lines)


def _format_news_message(news: list[dict], limit: int = 5) -> str:
    """Format top news section."""
    if not news:
        return ""
    lines = ["", "📰 <b>AI News &amp; Blogs</b>", ""]
    for i, n in enumerate(news[:limit], 1):
        title = _truncate(n.get("title", "Untitled"), 100)
        url = n.get("url", "")
        source = n.get("source", "")
        topic = n.get("topic", "")
        emoji = _topic_emoji(topic)

        if url:
            lines.append(f"<b>{i}.</b> {emoji} <a href=\"{url}\">{title}</a>")
        else:
            lines.append(f"<b>{i}.</b> {emoji} {title}")
        if source:
            lines.append(f"   <i>via {source}</i>")
        lines.append("")
    return "\n".join(lines)


def _format_rag_message(papers: list[dict], news: list[dict]) -> str:
    """Format RAG-specific highlights."""
    rag_papers = [p for p in papers if p.get("topic") == "RAG"][:3]
    rag_news = [n for n in news if n.get("topic") == "RAG"][:2]
    if not rag_papers and not rag_news:
        return ""

    lines = ["", "🔍 <b>RAG Highlights</b>", ""]
    for p in rag_papers:
        title = _truncate(p.get("title", ""), 100)
        url = p.get("url", "")
        if url:
            lines.append(f"  📄 <a href=\"{url}\">{title}</a>")
        else:
            lines.append(f"  📄 {title}")
    for n in rag_news:
        title = _truncate(n.get("title", ""), 100)
        url = n.get("url", "")
        if url:
            lines.append(f"  📰 <a href=\"{url}\">{title}</a>")
        else:
            lines.append(f"  📰 {title}")
    lines.append("")
    return "\n".join(lines)


def send_telegram_notification(digest: dict) -> bool:
    """Send the full digest as Telegram messages.

    Splits into multiple messages if content exceeds Telegram's 4096 char limit.
    Returns True if at least one message was sent.
    """
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        logger.info("Telegram credentials not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID) — skipping notification")
        return False

    papers = digest.get("papers", [])
    repos = digest.get("repos", [])
    news = digest.get("news", [])

    header = _format_header(digest)
    papers_msg = _format_papers_message(papers)
    repos_msg = _format_repos_message(repos)
    news_msg = _format_news_message(news)
    rag_msg = _format_rag_message(papers, news)

    messages = []
    current = header

    for section in [rag_msg, papers_msg, repos_msg, news_msg]:
        if not section:
            continue
        if len(current) + len(section) < MAX_MESSAGE_LENGTH:
            current += section
        else:
            messages.append(current)
            current = section

    if current:
        messages.append(current)

    success = False
    for i, msg in enumerate(messages):
        if _send_message(bot_token, chat_id, msg):
            success = True
            logger.info("Telegram message %d/%d sent (%d chars)", i + 1, len(messages), len(msg))
        else:
            logger.error("Telegram message %d/%d failed", i + 1, len(messages))

    if success:
        logger.info("Telegram digest sent successfully to chat %s (%d messages)", chat_id, len(messages))

    return success


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    sample_digest = {
        "date": "2026-02-27",
        "stats": {"papers": 626, "repos": 54, "news": 1640},
        "topic_counts": {"LLMs": 661, "Computer Vision": 267, "AI Agents": 121, "ML Research": 1014, "Products": 173, "RAG": 30},
        "papers": [
            {"title": "GPT-5: Scaling Language Models", "url": "https://arxiv.org/abs/2026.12345", "abstract": "Next-gen language model.", "topic": "LLMs"},
            {"title": "RAG-Fusion: Improved Retrieval", "url": "https://arxiv.org/abs/2026.99999", "abstract": "Better retrieval augmented generation.", "topic": "RAG"},
        ],
        "repos": [
            {"full_name": "openai/gpt-5", "url": "https://github.com/openai/gpt-5", "description": "GPT-5 implementation", "stars": 50000, "today_stars": 1200, "language": "Python"},
        ],
        "news": [
            {"title": "OpenAI Announces GPT-5", "url": "https://openai.com/blog/gpt-5", "source": "OpenAI Blog", "topic": "Products"},
        ],
    }

    success = send_telegram_notification(sample_digest)
    print(f"Notification sent: {success}")
