import json
import logging
import os
import time
from pathlib import Path

from openai import OpenAI, RateLimitError

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = (
    "Summarize this AI research paper in exactly 2 sentences for a technical audience. "
    "Focus on: what problem it solves, what approach it uses, why it matters. "
    "Be specific, avoid jargon where possible."
)

CACHE_PATH = Path(__file__).resolve().parent.parent / "output" / "summary_cache.json"


def _load_cache() -> dict[str, str]:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to load summary cache: %s", exc)
    return {}


def _save_cache(cache: dict[str, str]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        CACHE_PATH.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        logger.warning("Failed to save summary cache: %s", exc)


def _fallback_summary(abstract: str) -> str:
    truncated = (abstract or "")[:200].strip()
    return f"{truncated}..." if len(abstract or "") > 200 else truncated


def _call_openai(client: OpenAI, title: str, abstract: str, max_retries: int = 5) -> str:
    user_content = f"Title: {title}\n\nAbstract: {abstract}"
    delay = 1.0

    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SUMMARY_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,
                max_tokens=200,
            )
            return response.choices[0].message.content.strip()
        except RateLimitError:
            if attempt == max_retries:
                logger.error("Rate limit exceeded after %d retries for '%s'", max_retries, title)
                raise
            logger.warning("Rate limited (attempt %d/%d), retrying in %.1fs…", attempt, max_retries, delay)
            time.sleep(delay)
            delay *= 2

    return ""  # unreachable, satisfies type checker


def summarize_single(title: str, abstract: str) -> str | None:
    """Generate a 2-sentence summary for a single paper on demand.

    Returns the summary string, or None if the API key is missing.
    Uses cache to avoid re-summarizing the same paper.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    cache = _load_cache()
    cache_key = title.strip().lower()

    if cache_key in cache:
        logger.debug("Cache hit for '%s'", title)
        return cache[cache_key]

    client = OpenAI(api_key=api_key)
    summary = _call_openai(client, title, abstract)
    cache[cache_key] = summary
    _save_cache(cache)
    logger.info("Generated on-demand summary for '%s'", title[:60])
    return summary


def summarize_papers(papers: list[dict], max_papers: int = 10) -> list[dict]:
    """Generate 2-sentence summaries for a list of papers using GPT-4o-mini.

    Falls back to truncated abstracts when OPENAI_API_KEY is not set or on
    persistent API errors.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.info("OPENAI_API_KEY not set — using abstract fallback for summaries")

    client = OpenAI(api_key=api_key) if api_key else None
    cache = _load_cache()
    results: list[dict] = []
    cache_hits = 0

    for paper in papers[:max_papers]:
        title = paper.get("title", "")
        abstract = paper.get("abstract", "")
        cache_key = title.strip().lower()

        if cache_key in cache:
            paper["ai_summary"] = cache[cache_key]
            cache_hits += 1
            logger.debug("Cache hit for '%s'", title)
        elif client is None:
            paper["ai_summary"] = _fallback_summary(abstract)
        else:
            try:
                summary = _call_openai(client, title, abstract)
                paper["ai_summary"] = summary
                cache[cache_key] = summary
            except Exception:
                logger.exception("OpenAI call failed for '%s', using fallback", title)
                paper["ai_summary"] = _fallback_summary(abstract)

        results.append(paper)

    _save_cache(cache)
    logger.info(
        "Summarized %d papers (%d cache hits, %d new)",
        len(results),
        cache_hits,
        len(results) - cache_hits,
    )
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    sample_papers = [
        {
            "title": "Attention Is All You Need",
            "abstract": (
                "The dominant sequence transduction models are based on complex recurrent or "
                "convolutional neural networks that include an encoder and a decoder. The best "
                "performing models also connect the encoder and decoder through an attention "
                "mechanism. We propose a new simple network architecture, the Transformer, based "
                "solely on attention mechanisms, dispensing with recurrence and convolutions entirely."
            ),
        },
    ]

    summarized = summarize_papers(sample_papers)
    for p in summarized:
        print(f"\n{p['title']}\n  → {p['ai_summary']}")
