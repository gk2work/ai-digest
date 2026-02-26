"""Generate HTML and JSON digest reports."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def generate_json_report(
    papers: list[dict[str, Any]],
    repos: list[dict[str, Any]],
    news: list[dict[str, Any]],
) -> Path:
    """Save digest data as JSON file."""
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "papers": papers,
        "repos": repos,
        "news": news,
        "stats": {
            "papers": len(papers),
            "repos": len(repos),
            "news": len(news),
        },
    }
    path = OUTPUT_DIR / f"digest_{timestamp}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    logger.info("JSON report saved: %s (%d items total)", path.name, len(papers) + len(repos) + len(news))
    return path


def generate_html_report(
    papers: list[dict[str, Any]],
    repos: list[dict[str, Any]],
    news: list[dict[str, Any]],
) -> Path:
    """Generate a self-contained HTML digest report."""
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    generated_at = datetime.now(timezone.utc).strftime("%B %d, %Y at %H:%M UTC")

    def paper_cards(items: list[dict]) -> str:
        cards = []
        for p in items[:30]:
            topic = p.get("topic", "ML Research")
            summary = p.get("ai_summary", p.get("abstract", "")[:200])
            cards.append(f"""
            <div class="card">
                <span class="badge">{p.get('source', 'Unknown')}</span>
                <span class="topic-badge">{topic}</span>
                <h3><a href="{p.get('url', '#')}" target="_blank">{p.get('title', 'Untitled')}</a></h3>
                <p class="authors">{p.get('authors', 'Unknown authors')}</p>
                <p class="summary">{summary}</p>
            </div>""")
        return "\n".join(cards)

    def repo_cards(items: list[dict]) -> str:
        cards = []
        for r in items[:20]:
            cards.append(f"""
            <div class="card">
                <span class="badge">GitHub</span>
                <span class="lang-badge">{r.get('language', 'Unknown')}</span>
                <h3><a href="{r.get('url', '#')}" target="_blank">{r.get('full_name', r.get('name', 'Untitled'))}</a></h3>
                <p>{r.get('description', 'No description')}</p>
                <p class="stats">⭐ {r.get('stars', 0):,} &nbsp; 📈 +{r.get('today_stars', 0)} today</p>
            </div>""")
        return "\n".join(cards)

    def news_cards(items: list[dict]) -> str:
        cards = []
        for n in items[:20]:
            cards.append(f"""
            <div class="card">
                <span class="badge">{n.get('source', 'Blog')}</span>
                <h3><a href="{n.get('url', '#')}" target="_blank">{n.get('title', 'Untitled')}</a></h3>
                <p>{n.get('summary', '')[:250]}</p>
                <p class="date">{n.get('published_date', '')}</p>
            </div>""")
        return "\n".join(cards)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Daily Digest — {generated_at}</title>
<style>
  :root {{ --bg: #0a0e1a; --card: #111827; --text: #e5e7eb; --cyan: #00d4ff; --muted: #6b7280; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: var(--bg); color: var(--text); font-family: 'Segoe UI', sans-serif; padding: 2rem; }}
  h1 {{ color: var(--cyan); font-size: 2rem; margin-bottom: 0.5rem; }}
  h2 {{ color: var(--cyan); margin: 2rem 0 1rem; border-bottom: 1px solid #1f2937; padding-bottom: 0.5rem; }}
  .meta {{ color: var(--muted); margin-bottom: 2rem; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(350px, 1fr)); gap: 1rem; }}
  .card {{ background: var(--card); border-radius: 12px; padding: 1.25rem; border-top: 3px solid var(--cyan); }}
  .card h3 {{ margin: 0.75rem 0 0.5rem; font-size: 1rem; }}
  .card h3 a {{ color: var(--text); text-decoration: none; }}
  .card h3 a:hover {{ color: var(--cyan); }}
  .card p {{ color: var(--muted); font-size: 0.875rem; line-height: 1.5; }}
  .badge {{ background: #1e3a5f; color: var(--cyan); padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; }}
  .topic-badge {{ background: #1a1a2e; color: #a855f7; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; margin-left: 4px; }}
  .lang-badge {{ background: #1a2e1a; color: #39ff14; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; margin-left: 4px; }}
  .stats {{ color: #ffd700; font-size: 0.85rem; }}
  .authors {{ font-style: italic; }}
  .summary {{ margin-top: 0.5rem; }}
</style>
</head>
<body>
<h1>🤖 AI Daily Digest</h1>
<p class="meta">Generated: {generated_at} &bull; {len(papers)} papers &bull; {len(repos)} repos &bull; {len(news)} news</p>

<h2>📄 Research Papers</h2>
<div class="cards">{paper_cards(papers)}</div>

<h2>⭐ GitHub Trending</h2>
<div class="cards">{repo_cards(repos)}</div>

<h2>📰 News & Blogs</h2>
<div class="cards">{news_cards(news)}</div>
</body>
</html>"""

    path = OUTPUT_DIR / f"digest_{timestamp}.html"
    with open(path, "w") as f:
        f.write(html)
    logger.info("HTML report saved: %s", path.name)
    return path


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    sample_papers = [{"title": "Test Paper", "url": "#", "source": "ArXiv", "authors": "Author", "abstract": "A test abstract.", "topic": "LLMs"}]
    sample_repos = [{"name": "test-repo", "full_name": "user/test-repo", "url": "#", "stars": 100, "today_stars": 10, "language": "Python", "description": "A test repo"}]
    sample_news = [{"title": "Test News", "url": "#", "source": "OpenAI Blog", "summary": "Test summary", "published_date": "2025-02-27"}]
    generate_json_report(sample_papers, sample_repos, sample_news)
    generate_html_report(sample_papers, sample_repos, sample_news)
    print("Reports generated in output/")
