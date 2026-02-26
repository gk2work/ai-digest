"""FastAPI server for AI Daily Digest pipeline."""

import json
import logging
import os
import re
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
ARCHIVE_PATH = OUTPUT_DIR / "archive.json"


def _load_archive() -> dict[str, Any]:
    """Load the cumulative archive, or return empty structure."""
    if ARCHIVE_PATH.exists():
        try:
            with open(ARCHIVE_PATH) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Failed to load archive: %s", e)
    return {"last_updated": None, "papers": [], "repos": [], "news": [], "stats": {"papers": 0, "repos": 0, "news": 0}}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the background scheduler and Telegram bot on app startup."""
    bg_scheduler = None
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        bg_scheduler = BackgroundScheduler()
        bg_scheduler.add_job(
            _run_pipeline_job,
            "cron",
            hour=20,
            minute=0,
            timezone="Asia/Kolkata",
            id="daily_digest_auto",
            name="Auto Daily Digest (8PM IST)",
            misfire_grace_time=3600,
        )
        bg_scheduler.start()
        logger.info("Auto-scheduler started — pipeline will run daily at 8:00 PM IST")
    except Exception as e:
        logger.warning("Could not start auto-scheduler: %s", e)

    try:
        from notifiers.telegram_bot import start_bot
        start_bot()
    except Exception as e:
        logger.warning("Could not start Telegram bot: %s", e)

    yield

    if bg_scheduler:
        bg_scheduler.shutdown(wait=False)


def _run_pipeline_job():
    """Wrapper for the scheduled pipeline run."""
    try:
        from scheduler import run_pipeline
        logger.info("Auto-scheduled pipeline run starting (8PM IST)")
        run_pipeline()
    except Exception as e:
        logger.error("Scheduled pipeline run failed: %s", e)


app = FastAPI(title="AI Daily Digest", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "ok", "service": "AI Daily Digest", "docs": "/docs"}


@app.get("/api/digest")
async def get_digest():
    """Return digest data — serves from archive.json if available, else latest snapshot."""
    if ARCHIVE_PATH.exists():
        try:
            with open(ARCHIVE_PATH) as f:
                data = json.load(f)
            return JSONResponse(content=data)
        except Exception:
            pass

    json_files = sorted(OUTPUT_DIR.glob("digest_*.json"), reverse=True)
    if not json_files:
        return JSONResponse(content={
            "generated_at": None, "papers": [], "repos": [], "news": [],
            "stats": {"papers": 0, "repos": 0, "news": 0},
        })
    with open(json_files[0]) as f:
        return JSONResponse(content=json.load(f))


@app.get("/api/digest/html")
async def get_digest_html():
    """Return the latest HTML report."""
    html_files = sorted(OUTPUT_DIR.glob("digest_*.html"), reverse=True)
    if not html_files:
        return HTMLResponse("<h1>No digest generated yet</h1><p>Run the pipeline first.</p>")
    with open(html_files[0]) as f:
        return HTMLResponse(f.read())


# --- Pipeline execution ---

_pipeline_lock = threading.Lock()
_pipeline_status = {"running": False, "last_result": None, "last_error": None}


@app.post("/api/run")
async def run_pipeline_now():
    """Trigger the pipeline in a background thread."""
    if _pipeline_status["running"]:
        return {"status": "already_running"}

    def _run():
        from scheduler import run_pipeline
        _pipeline_status["running"] = True
        _pipeline_status["last_error"] = None
        try:
            result = run_pipeline()
            _pipeline_status["last_result"] = result
        except Exception as e:
            logger.error("Pipeline run failed: %s", e)
            _pipeline_status["last_error"] = str(e)
        finally:
            _pipeline_status["running"] = False

    threading.Thread(target=_run, daemon=True).start()
    return {"status": "started"}


@app.get("/api/run/status")
async def pipeline_status():
    """Check if the pipeline is currently running."""
    return _pipeline_status


# --- On-demand summarization ---

class SummarizeRequest(BaseModel):
    title: str
    abstract: str


@app.post("/api/summarize")
async def summarize_paper(req: SummarizeRequest):
    """Generate an AI summary for a single paper on demand."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return JSONResponse(status_code=200, content={"ai_summary": None, "error": "OPENAI_API_KEY not configured"})

    from processors.summarizer import summarize_single
    try:
        summary = summarize_single(req.title, req.abstract)
        return {"ai_summary": summary}
    except Exception as e:
        logger.error("Summarization failed: %s", e)
        return JSONResponse(status_code=200, content={"ai_summary": None, "error": str(e)})


# --- RAG Q&A endpoint ---

class AskRequest(BaseModel):
    question: str


def _search_digest(question: str, max_results: int = 5) -> list[dict]:
    """Simple keyword search across digest data to find relevant context."""
    archive = _load_archive()
    all_items = []
    for paper in archive.get("papers", []):
        all_items.append({
            "title": paper.get("title", ""),
            "text": f"{paper.get('title', '')} {paper.get('abstract', '')}",
            "url": paper.get("url", ""),
            "source": paper.get("source", ""),
            "abstract": paper.get("abstract", "")[:300],
            "type": "paper",
        })
    for repo in archive.get("repos", []):
        all_items.append({
            "title": repo.get("full_name", repo.get("name", "")),
            "text": f"{repo.get('name', '')} {repo.get('description', '')}",
            "url": repo.get("url", ""),
            "source": "GitHub",
            "abstract": repo.get("description", "")[:300],
            "type": "repo",
        })
    for news in archive.get("news", []):
        all_items.append({
            "title": news.get("title", ""),
            "text": f"{news.get('title', '')} {news.get('summary', '')}",
            "url": news.get("url", ""),
            "source": news.get("source", ""),
            "abstract": news.get("summary", "")[:300],
            "type": "news",
        })

    query_words = set(re.findall(r'\w+', question.lower()))
    query_words -= {"what", "is", "the", "are", "how", "does", "do", "a", "an", "in", "of", "to", "for", "and", "or", "about", "latest", "recent", "new", "today"}

    scored = []
    for item in all_items:
        item_words = set(re.findall(r'\w+', item["text"].lower()))
        overlap = len(query_words & item_words)
        if overlap > 0:
            scored.append((overlap, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:max_results]]


@app.post("/api/ask")
async def ask_question(req: AskRequest):
    """RAG-powered Q&A: search digest, then answer with GPT using context."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return JSONResponse(status_code=200, content={
            "answer": None, "sources": [],
            "error": "OPENAI_API_KEY not configured. Set it in .env to use Ask AI.",
        })

    sources = _search_digest(req.question)
    if not sources:
        return {"answer": "I couldn't find any relevant items in the current digest for your question. Try running the pipeline first or asking about a different topic.", "sources": []}

    context_parts = []
    for i, s in enumerate(sources, 1):
        context_parts.append(f"[{i}] {s['title']}\nSource: {s['source']}\n{s['abstract']}")
    context = "\n\n".join(context_parts)

    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": (
                    "You are an AI research assistant. Answer the user's question based ONLY on the provided context from today's AI digest. "
                    "Cite sources using [1], [2], etc. Be concise and specific. If the context doesn't contain enough info, say so."
                )},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {req.question}"},
            ],
            temperature=0.3,
            max_tokens=500,
        )
        answer = response.choices[0].message.content.strip()
    except Exception as e:
        logger.error("Ask AI failed: %s", e)
        return JSONResponse(status_code=200, content={"answer": None, "sources": sources, "error": str(e)})

    return {"answer": answer, "sources": [{"title": s["title"], "url": s["url"], "source": s["source"], "abstract": s["abstract"]} for s in sources]}


# --- Health ---

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "telegram_configured": bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID")),
        "archive_exists": ARCHIVE_PATH.exists(),
        "auto_scheduler": True,
    }


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    logger.info("Starting AI Daily Digest API on %s:%d", host, port)
    uvicorn.run(app, host=host, port=port)
