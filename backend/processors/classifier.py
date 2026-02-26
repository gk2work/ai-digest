import logging
import re

logger = logging.getLogger(__name__)

TOPIC_KEYWORDS: dict[str, list[str]] = {
    "LLMs": [
        "language model", "transformer", "gpt", "llm", "bert",
        "tokeniz", "instruction tuning", "rlhf", "alignment",
        "chat", "prompt", "fine-tun",
    ],
    "Computer Vision": [
        "image", "vision", "object detection", "segmentation",
        "diffusion", "gan", "video", "visual", "nerf", "3d", "point cloud",
    ],
    "AI Agents": [
        "agent", "tool use", "planning", "reasoning",
        "chain of thought", "react", "autonomous", "multi-agent",
    ],
    "Products": [
        "product", "launch", "release", "api", "platform",
        "app", "startup", "funding", "commercial",
    ],
    "RAG": [
        "retrieval augmented", "retrieval-augmented", "vector search",
        "embedding retrieval", "knowledge grounding", "dense retrieval",
        "semantic search", "document retrieval", "knowledge base",
        "vector database", "vector store", "chunking strategy",
        "hybrid search", "reranking", "re-ranking",
        "passage retrieval", "open-domain question answering",
        "knowledge-intensive", "grounded generation",
    ],
}

_RAG_WORD_PATTERNS = [re.compile(r'\brag\b'), re.compile(r'\brags\b')]

TOPIC_BOOST: dict[str, float] = {
    "RAG": 2.0,
}

DEFAULT_TOPIC = "ML Research"


def classify_topic(title: str, abstract: str) -> str:
    """Classify a paper into a topic based on keyword matching.

    RAG keywords get a 2x score boost since RAG papers almost always also
    contain LLM/ML keywords which would otherwise win.
    """
    text = f"{title} {abstract}".lower()

    scores: dict[str, float] = {}
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if topic == "RAG":
            score += sum(1 for pat in _RAG_WORD_PATTERNS if pat.search(text))
        if score > 0:
            boost = TOPIC_BOOST.get(topic, 1.0)
            scores[topic] = score * boost

    if not scores:
        logger.debug("No keyword match for '%s' — defaulting to %s", title, DEFAULT_TOPIC)
        return DEFAULT_TOPIC

    best_topic = max(scores, key=scores.get)  # type: ignore[arg-type]
    logger.debug("Classified '%s' as %s (scores: %s)", title, best_topic, scores)
    return best_topic


def classify_items(items: list[dict]) -> list[dict]:
    """Add a 'topic' key to each item based on keyword classification."""
    topic_counts: dict[str, int] = {}

    for item in items:
        title = item.get("title", "")
        abstract = item.get("abstract", "")
        topic = classify_topic(title, abstract)
        item["topic"] = topic
        topic_counts[topic] = topic_counts.get(topic, 0) + 1

    logger.info("Classified %d items: %s", len(items), topic_counts)
    return items


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    sample_items = [
        {
            "title": "GPT-5: Scaling Language Models Further",
            "abstract": "We present a new large language model with improved instruction tuning and RLHF alignment.",
        },
        {
            "title": "DiffusionNet: High-Resolution Image Synthesis",
            "abstract": "A novel diffusion-based approach for image generation with superior visual quality.",
        },
        {
            "title": "AutoAgent: Autonomous Tool-Using AI Agents",
            "abstract": "We introduce an autonomous agent framework with chain of thought reasoning and tool use.",
        },
        {
            "title": "RAG-Fusion: Improving Retrieval Augmented Generation",
            "abstract": "We propose a retrieval augmented generation method with dense retrieval and reranking for knowledge-intensive tasks.",
        },
        {
            "title": "Efficient Gradient Descent Variants",
            "abstract": "A survey of optimization methods for deep neural network training.",
        },
    ]

    classified = classify_items(sample_items)
    for item in classified:
        print(f"  [{item['topic']}] {item['title']}")
