"""Interactive Telegram bot — serves as a full digest interface via chat commands.

Commands:
  /start, /help  — show menu
  /digest        — full summary with stats and top picks
  /papers        — top 10 papers
  /repos         — trending GitHub repos
  /news          — top news & blog posts
  /rag           — RAG-specific highlights
  /llms          — LLM papers & news
  /cv            — Computer Vision items
  /agents        — AI Agents items
  /products      — Product launches
  /topics        — topic breakdown with counts
  /ask <question>— ask AI about the digest (uses GPT)
"""

import json
import logging
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API = "https://api.telegram.org/bot{token}"
ARCHIVE_PATH = Path(__file__).resolve().parent.parent / "output" / "archive.json"
MAX_MSG = 4000


def _load_archive() -> dict[str, Any]:
    if ARCHIVE_PATH.exists():
        try:
            with open(ARCHIVE_PATH) as f:
                return json.load(f)
        except Exception:
            pass
    return {"papers": [], "repos": [], "news": []}


def _send(token: str, chat_id: int, text: str, parse_mode: str = "HTML") -> bool:
    url = f"{TELEGRAM_API.format(token=token)}/sendMessage"
    try:
        resp = requests.post(url, json={
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }, timeout=15)
        return resp.ok
    except Exception as e:
        logger.error("Telegram send failed: %s", e)
        return False


def _send_long(token: str, chat_id: int, text: str) -> None:
    """Split and send messages exceeding Telegram's 4096 char limit."""
    if len(text) <= MAX_MSG:
        _send(token, chat_id, text)
        return
    lines = text.split("\n")
    chunk = ""
    for line in lines:
        if len(chunk) + len(line) + 1 > MAX_MSG:
            _send(token, chat_id, chunk)
            chunk = line
        else:
            chunk = f"{chunk}\n{line}" if chunk else line
    if chunk:
        _send(token, chat_id, chunk)


def _trunc(s: str, n: int = 120) -> str:
    return s if len(s) <= n else s[:n - 3] + "..."


def _emoji(topic: str) -> str:
    return {"LLMs": "🤖", "Computer Vision": "👁", "AI Agents": "🧠",
            "Products": "🚀", "RAG": "🔍", "ML Research": "📊"}.get(topic, "📌")


# ── Command handlers ──────────────────────────────────────────

def _cmd_start(token: str, chat_id: int) -> None:
    text = (
        "🤖 <b>AI Daily Digest Bot</b>\n\n"
        "I serve your daily AI research digest right here in Telegram.\n\n"
        "📋 <b>Commands:</b>\n"
        "  /digest — Full summary + top picks\n"
        "  /papers — Top research papers\n"
        "  /repos — Trending GitHub repos\n"
        "  /news — AI news & blogs\n"
        "  /rag — RAG highlights\n"
        "  /llms — LLM papers & news\n"
        "  /cv — Computer Vision items\n"
        "  /agents — AI Agents items\n"
        "  /products — Product launches\n"
        "  /topics — Topic breakdown\n"
        "  /ask &lt;question&gt; — Ask AI about the digest\n\n"
        "Data refreshes daily at 8:00 PM IST automatically."
    )
    _send(token, chat_id, text)


def _cmd_digest(token: str, chat_id: int) -> None:
    archive = _load_archive()
    papers = archive.get("papers", [])
    repos = archive.get("repos", [])
    news = archive.get("news", [])
    updated = archive.get("last_updated", "Unknown")

    topic_counts: dict[str, int] = {}
    for item in papers + news:
        t = item.get("topic", "ML Research")
        topic_counts[t] = topic_counts.get(t, 0) + 1

    lines = [
        "🤖 <b>AI Daily Digest</b>",
        f"📅 Last updated: {updated[:16] if updated else 'N/A'}",
        "",
        "📈 <b>Numbers</b>",
        f"  📄 Papers: <b>{len(papers)}</b>",
        f"  ⭐ Repos: <b>{len(repos)}</b>",
        f"  📰 News: <b>{len(news)}</b>",
        "",
        "🏷 <b>By Topic</b>",
    ]
    for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
        lines.append(f"  {_emoji(topic)} {topic}: {count}")

    lines.append("\n📄 <b>Top 5 Papers</b>\n")
    for i, p in enumerate(papers[:5], 1):
        title = _trunc(p.get("title", ""), 90)
        url = p.get("url", "")
        topic = p.get("topic", "")
        link = f'<a href="{url}">{title}</a>' if url else title
        lines.append(f"<b>{i}.</b> {_emoji(topic)} {link}")
        if topic:
            lines.append(f"   <i>[{topic}]</i>")

    lines.append("\n⭐ <b>Top 3 Repos</b>\n")
    for i, r in enumerate(repos[:3], 1):
        name = r.get("full_name", r.get("name", ""))
        url = r.get("url", "")
        stars = r.get("stars", 0)
        link = f'<a href="{url}">{name}</a>' if url else name
        lines.append(f"<b>{i}.</b> {link} ⭐{stars:,}")

    lines.append("\n📰 <b>Top 3 News</b>\n")
    for i, n in enumerate(news[:3], 1):
        title = _trunc(n.get("title", ""), 90)
        url = n.get("url", "")
        src = n.get("source", "")
        link = f'<a href="{url}">{title}</a>' if url else title
        lines.append(f"<b>{i}.</b> {link}")
        if src:
            lines.append(f"   <i>via {src}</i>")

    lines.append("\n💡 Use /papers, /repos, /news for more, or /ask to query AI.")
    _send_long(token, chat_id, "\n".join(lines))


def _cmd_papers(token: str, chat_id: int, topic_filter: str | None = None) -> None:
    archive = _load_archive()
    papers = archive.get("papers", [])
    if topic_filter:
        papers = [p for p in papers if p.get("topic") == topic_filter]

    label = f"{topic_filter} Papers" if topic_filter else "Research Papers"
    emoji = _emoji(topic_filter) if topic_filter else "📄"

    if not papers:
        _send(token, chat_id, f"{emoji} No {label.lower()} found in the current digest.")
        return

    lines = [f"{emoji} <b>{label}</b> ({len(papers)} total)\n"]
    for i, p in enumerate(papers[:15], 1):
        title = _trunc(p.get("title", ""), 85)
        url = p.get("url", "")
        topic = p.get("topic", "")
        abstract = _trunc(p.get("abstract", ""), 140)
        link = f'<a href="{url}">{title}</a>' if url else title
        lines.append(f"<b>{i}.</b> {_emoji(topic)} {link}")
        if abstract:
            lines.append(f"   {abstract}")
        lines.append("")

    if len(papers) > 15:
        lines.append(f"<i>...and {len(papers) - 15} more. Check the web dashboard for full list.</i>")

    _send_long(token, chat_id, "\n".join(lines))


def _cmd_repos(token: str, chat_id: int) -> None:
    archive = _load_archive()
    repos = archive.get("repos", [])

    if not repos:
        _send(token, chat_id, "⭐ No trending repos in the current digest.")
        return

    lines = [f"⭐ <b>Trending GitHub Repos</b> ({len(repos)} total)\n"]
    for i, r in enumerate(repos[:10], 1):
        name = r.get("full_name", r.get("name", ""))
        url = r.get("url", "")
        desc = _trunc(r.get("description", ""), 120)
        stars = r.get("stars", 0)
        today = r.get("today_stars", 0)
        lang = r.get("language", "")

        link = f'<a href="{url}">{name}</a>' if url else name
        meta = f"⭐ {stars:,}"
        if today:
            meta += f" (+{today} today)"
        if lang:
            meta += f" • {lang}"

        lines.append(f"<b>{i}.</b> {link}")
        lines.append(f"   {meta}")
        if desc:
            lines.append(f"   {desc}")
        lines.append("")

    _send_long(token, chat_id, "\n".join(lines))


def _cmd_news(token: str, chat_id: int, topic_filter: str | None = None) -> None:
    archive = _load_archive()
    news = archive.get("news", [])
    if topic_filter:
        news = [n for n in news if n.get("topic") == topic_filter]

    label = f"{topic_filter} News" if topic_filter else "AI News & Blogs"

    if not news:
        _send(token, chat_id, f"📰 No {label.lower()} found in the current digest.")
        return

    lines = [f"📰 <b>{label}</b> ({len(news)} total)\n"]
    for i, n in enumerate(news[:10], 1):
        title = _trunc(n.get("title", ""), 90)
        url = n.get("url", "")
        src = n.get("source", "")
        topic = n.get("topic", "")
        link = f'<a href="{url}">{title}</a>' if url else title
        lines.append(f"<b>{i}.</b> {_emoji(topic)} {link}")
        if src:
            lines.append(f"   <i>via {src}</i>")
        lines.append("")

    if len(news) > 10:
        lines.append(f"<i>...and {len(news) - 10} more.</i>")

    _send_long(token, chat_id, "\n".join(lines))


def _cmd_topics(token: str, chat_id: int) -> None:
    archive = _load_archive()
    papers = archive.get("papers", [])
    news = archive.get("news", [])

    paper_topics: dict[str, int] = {}
    news_topics: dict[str, int] = {}
    for p in papers:
        t = p.get("topic", "ML Research")
        paper_topics[t] = paper_topics.get(t, 0) + 1
    for n in news:
        t = n.get("topic", "ML Research")
        news_topics[t] = news_topics.get(t, 0) + 1

    all_topics = sorted(set(list(paper_topics.keys()) + list(news_topics.keys())))

    lines = ["🏷 <b>Topic Breakdown</b>\n"]
    lines.append(f"{'Topic':<20} {'Papers':>7} {'News':>7} {'Total':>7}")
    lines.append("─" * 44)
    for t in sorted(all_topics, key=lambda x: paper_topics.get(x, 0) + news_topics.get(x, 0), reverse=True):
        pc = paper_topics.get(t, 0)
        nc = news_topics.get(t, 0)
        lines.append(f"{_emoji(t)} {t:<17} {pc:>5}   {nc:>5}   {pc+nc:>5}")

    lines.append(f"\n📄 Total papers: {len(papers)}")
    lines.append(f"📰 Total news: {len(news)}")
    lines.append(f"⭐ Total repos: {len(archive.get('repos', []))}")
    lines.append("\n💡 Use /llms, /cv, /rag, /agents, /products to filter by topic.")

    _send(token, chat_id, "\n".join(lines))


def _cmd_ask(token: str, chat_id: int, question: str) -> None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        _send(token, chat_id, "⚠️ OpenAI API key not configured. Cannot answer questions.")
        return

    if not question.strip():
        _send(token, chat_id, "❓ Usage: /ask &lt;your question&gt;\n\nExample: /ask What are the latest advances in RAG?")
        return

    _send(token, chat_id, "🤔 Thinking...")

    archive = _load_archive()
    all_items = []
    for p in archive.get("papers", []):
        all_items.append({"title": p.get("title", ""), "text": f"{p.get('title', '')} {p.get('abstract', '')}", "source": p.get("source", ""), "url": p.get("url", ""), "abstract": p.get("abstract", "")[:300]})
    for r in archive.get("repos", []):
        all_items.append({"title": r.get("full_name", ""), "text": f"{r.get('name', '')} {r.get('description', '')}", "source": "GitHub", "url": r.get("url", ""), "abstract": r.get("description", "")[:300]})
    for n in archive.get("news", []):
        all_items.append({"title": n.get("title", ""), "text": f"{n.get('title', '')} {n.get('summary', '')}", "source": n.get("source", ""), "url": n.get("url", ""), "abstract": n.get("summary", "")[:300]})

    query_words = set(re.findall(r'\w+', question.lower()))
    query_words -= {"what", "is", "the", "are", "how", "does", "do", "a", "an", "in", "of", "to", "for", "and", "or", "about", "latest", "recent", "new", "today"}

    scored = []
    for item in all_items:
        item_words = set(re.findall(r'\w+', item["text"].lower()))
        overlap = len(query_words & item_words)
        if overlap > 0:
            scored.append((overlap, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    sources = [item for _, item in scored[:5]]

    if not sources:
        _send(token, chat_id, "🤷 Couldn't find relevant items for your question. Try a different query.")
        return

    context_parts = []
    for i, s in enumerate(sources, 1):
        context_parts.append(f"[{i}] {s['title']}\nSource: {s['source']}\n{s['abstract']}")
    context = "\n\n".join(context_parts)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an AI research assistant. Answer based ONLY on the provided context from today's AI digest. Cite sources using [1], [2], etc. Be concise."},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            temperature=0.3,
            max_tokens=500,
        )
        answer = response.choices[0].message.content.strip()
    except Exception as e:
        _send(token, chat_id, f"⚠️ AI error: {e}")
        return

    lines = [f"💡 <b>Answer</b>\n\n{answer}\n\n📎 <b>Sources</b>\n"]
    for i, s in enumerate(sources, 1):
        title = _trunc(s["title"], 80)
        url = s.get("url", "")
        link = f'<a href="{url}">{title}</a>' if url else title
        lines.append(f"[{i}] {link}")
        if s.get("source"):
            lines.append(f"    <i>{s['source']}</i>")

    _send_long(token, chat_id, "\n".join(lines))


# ── Command router ────────────────────────────────────────────

TOPIC_COMMANDS = {
    "/rag": "RAG",
    "/llms": "LLMs",
    "/cv": "Computer Vision",
    "/agents": "AI Agents",
    "/products": "Products",
    "/ml": "ML Research",
}


def _handle_message(token: str, message: dict) -> None:
    chat_id = message.get("chat", {}).get("id")
    text = (message.get("text") or "").strip()
    if not chat_id or not text:
        return

    cmd = text.split()[0].lower().split("@")[0]
    args = text[len(cmd):].strip()

    if cmd in ("/start", "/help"):
        _cmd_start(token, chat_id)
    elif cmd == "/digest":
        _cmd_digest(token, chat_id)
    elif cmd == "/papers":
        _cmd_papers(token, chat_id)
    elif cmd == "/repos":
        _cmd_repos(token, chat_id)
    elif cmd == "/news":
        _cmd_news(token, chat_id)
    elif cmd == "/topics":
        _cmd_topics(token, chat_id)
    elif cmd == "/ask":
        _cmd_ask(token, chat_id, args)
    elif cmd in TOPIC_COMMANDS:
        topic = TOPIC_COMMANDS[cmd]
        _cmd_papers(token, chat_id, topic_filter=topic)
        _cmd_news(token, chat_id, topic_filter=topic)
    else:
        _send(token, chat_id, "❓ Unknown command. Use /help to see available commands.")


# ── Bot polling loop ──────────────────────────────────────────

def _poll_loop(token: str) -> None:
    """Long-polling loop that processes incoming messages."""
    url = f"{TELEGRAM_API.format(token=token)}/getUpdates"
    offset = 0
    logger.info("Telegram bot polling started")

    while True:
        try:
            resp = requests.get(url, params={"offset": offset, "timeout": 30}, timeout=35)
            if not resp.ok:
                logger.warning("Telegram getUpdates returned %d", resp.status_code)
                time.sleep(5)
                continue

            data = resp.json()
            for update in data.get("result", []):
                offset = update["update_id"] + 1
                if "message" in update:
                    try:
                        _handle_message(token, update["message"])
                    except Exception as e:
                        logger.error("Error handling Telegram message: %s", e)
        except requests.exceptions.Timeout:
            continue
        except Exception as e:
            logger.error("Telegram polling error: %s", e)
            time.sleep(5)


def start_bot() -> threading.Thread | None:
    """Start the Telegram bot in a background daemon thread.

    Returns the thread, or None if credentials are missing.
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.info("TELEGRAM_BOT_TOKEN not set — Telegram bot disabled")
        return None

    thread = threading.Thread(target=_poll_loop, args=(token,), daemon=True, name="telegram-bot")
    thread.start()
    logger.info("Telegram bot started in background thread")
    return thread
