import logging
import re
import string

logger = logging.getLogger(__name__)


def _normalize(text: str) -> str:
    text = text.lower().strip()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return re.sub(r"\s+", " ", text)


def _similarity_ratio(a: str, b: str) -> float:
    """Character-level similarity using the simple ratio (Dice-like coefficient).

    2 * |common| / (|a| + |b|) where common is computed via a two-pointer pass
    on sorted character lists. This avoids external dependencies while giving a
    reasonable approximation for near-duplicate title detection.
    """
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0

    sorted_a = sorted(a)
    sorted_b = sorted(b)
    i = j = common = 0
    while i < len(sorted_a) and j < len(sorted_b):
        if sorted_a[i] == sorted_b[j]:
            common += 1
            i += 1
            j += 1
        elif sorted_a[i] < sorted_b[j]:
            i += 1
        else:
            j += 1

    return (2 * common) / (len(a) + len(b))


def _richer_item(a: dict, b: dict) -> dict:
    """Return whichever item has more populated fields."""
    score_a = sum(1 for v in a.values() if v)
    score_b = sum(1 for v in b.values() if v)
    return a if score_a >= score_b else b


def deduplicate(items: list[dict], similarity_threshold: float = 0.9) -> list[dict]:
    """Remove duplicates based on normalized title similarity and URL overlap."""
    if not items:
        return []

    seen_urls: dict[str, int] = {}
    normalized_titles: list[str] = []
    kept: list[dict] = []

    for item in items:
        url = (item.get("url") or item.get("link") or "").strip()
        title_norm = _normalize(item.get("title", ""))

        if url and url in seen_urls:
            idx = seen_urls[url]
            kept[idx] = _richer_item(kept[idx], item)
            logger.debug("URL duplicate removed: %s", url)
            continue

        is_dup = False
        for idx, existing_title in enumerate(normalized_titles):
            if _similarity_ratio(title_norm, existing_title) >= similarity_threshold:
                kept[idx] = _richer_item(kept[idx], item)
                logger.debug("Title duplicate removed: '%s' ≈ '%s'", title_norm, existing_title)
                is_dup = True
                break

        if not is_dup:
            if url:
                seen_urls[url] = len(kept)
            normalized_titles.append(title_norm)
            kept.append(item)

    removed = len(items) - len(kept)
    logger.info("Deduplication: %d items → %d kept (%d duplicates removed)", len(items), len(kept), removed)
    return kept


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    sample_items = [
        {"title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762", "abstract": "Full abstract here."},
        {"title": "Attention is All You Need!", "url": "https://arxiv.org/abs/1706.03762v2", "abstract": ""},
        {"title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762"},
        {"title": "BERT: Pre-training of Deep Bidirectional Transformers", "url": "https://arxiv.org/abs/1810.04805"},
        {"title": "A Completely Different Paper", "url": "https://example.com/paper1"},
    ]

    deduped = deduplicate(sample_items)
    print(f"\n{len(sample_items)} → {len(deduped)} items after deduplication:")
    for item in deduped:
        print(f"  - {item['title']}")
