# AI Daily Digest

A full-stack pipeline that fetches, classifies, and delivers daily AI research updates — as a web dashboard, an interactive Telegram bot, and auto-archived GitHub snapshots.

The pipeline runs automatically at **8:00 PM IST** every day, collecting papers, trending repos, and news across six AI topics.

---

## Screenshots & Demo

| Web Dashboard | Telegram Bot |
|:---:|:---:|
| `http://localhost:5173` | `@codek_ai_insights_bot` |

---

## Features

### Web Dashboard (React + Tailwind)

- **Papers** — ArXiv, Hugging Face Daily Papers, Papers With Code with on-demand GPT-4o-mini summaries
- **GitHub** — Trending repos for LLM, ML, AI Agents, CV, RAG, diffusion
- **News** — Aggregated from OpenAI, DeepMind, Meta AI, Microsoft Research, HuggingFace, MIT News
- **Milestones** — 20+ landmark AI papers in a timeline view (Transformers, GPT-4, DALL-E 3, etc.)
- **Read Later** — Bookmark any item, add personal notes, mark as read, export to JSON
- **Ask AI** — RAG-powered Q&A: ask natural-language questions and get cited answers from the digest
- **Topic Filters** — LLMs, Computer Vision, AI Agents, Products, RAG, ML Research
- **Date Filters** — Today, This Week, This Month, This Year, or by specific year
- **Live IST Clock** — Header displays current IST time and date
- **Run Pipeline** — One-click manual trigger with real-time status feedback

### Telegram Bot (Interactive)

The bot runs as a background service and responds to commands:

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and command menu |
| `/digest` | Full summary — stats, top papers, repos, news |
| `/papers` | Top 15 research papers with abstracts |
| `/repos` | Top 10 trending GitHub repos with stars and descriptions |
| `/news` | Top 10 news and blog articles |
| `/topics` | Topic breakdown with paper/news counts |
| `/rag` | RAG-specific papers and news |
| `/llms` | LLM papers and news |
| `/cv` | Computer Vision items |
| `/agents` | AI Agents items |
| `/products` | Product launches |
| `/ask <question>` | Ask AI about the digest (GPT-4o-mini with context retrieval) |

### Automation & Archival

- **Auto-scheduler** — APScheduler runs the pipeline at 8:00 PM IST daily
- **Incremental data** — New results are merged into `archive.json`, never overwritten
- **GitHub archival** — After each run, daily JSON + HTML snapshots are pushed to a GitHub repo with IST-stamped commit messages
- **Auto-updated README** — The archive repo README updates with a table linking to every daily digest

---

## Quick Start

### 1. Backend

```bash
cd ai-digest/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # fill in your API keys
python main.py               # starts FastAPI on :8000 + Telegram bot + scheduler
```

### 2. Frontend

```bash
cd ai-digest/frontend
npm install
npm run dev                  # starts Vite dev server on :5173
```

### 3. Run Pipeline Manually

Either click **Run Pipeline** in the web dashboard, or:

```bash
cd ai-digest/backend
source venv/bin/activate
python scheduler.py --now
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in the values:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | For AI features | GPT-4o-mini — powers on-demand summaries and Ask AI / RAG Q&A |
| `TELEGRAM_BOT_TOKEN` | For Telegram | Bot token from [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | For Telegram | Your chat ID (send `/start` to the bot, then check `getUpdates`) |
| `GITHUB_TOKEN` | For archival | Personal access token with `repo` scope |
| `GITHUB_ARCHIVE_REPO` | For archival | Target repo in `username/repo` format (e.g. `gk2work/ai-digest`) |
| `HOST` | Optional | Server bind address (default `0.0.0.0`) |
| `PORT` | Optional | Server port (default `8000`) |

---

## Data Sources

| Source | What it fetches | Method |
|--------|----------------|--------|
| **ArXiv** | cs.AI, cs.LG, cs.CL, cs.CV, cs.IR | RSS feeds |
| **Hugging Face** | Daily trending papers | REST API |
| **Papers With Code** | Trending papers | REST API |
| **GitHub** | Trending AI repositories | HTML scraping |
| **Reddit** | r/MachineLearning, r/LocalLLaMA, r/artificial, r/LangChain, r/Rag | JSON API |
| **Blog RSS** | OpenAI, DeepMind, Meta AI, Microsoft Research, HuggingFace, MIT News | RSS/Atom feeds |

---

## Project Structure

```
ai-digest/
├── backend/
│   ├── main.py                      # FastAPI app, API endpoints, lifespan (scheduler + bot)
│   ├── scheduler.py                 # Pipeline orchestrator — fetch, classify, dedupe, archive
│   ├── report_generator.py          # Generates HTML + JSON digest reports
│   ├── requirements.txt             # Python dependencies
│   ├── fetchers/
│   │   ├── arxiv_fetcher.py         # ArXiv RSS
│   │   ├── huggingface_fetcher.py   # HuggingFace Daily Papers API
│   │   ├── pwc_fetcher.py           # Papers With Code API
│   │   ├── github_fetcher.py        # GitHub Trending scraper
│   │   ├── reddit_fetcher.py        # Reddit JSON API
│   │   └── blog_fetcher.py          # Multi-source RSS aggregator
│   ├── processors/
│   │   ├── classifier.py            # Keyword-based topic classification (6 topics)
│   │   ├── deduplicator.py          # Title similarity + URL deduplication
│   │   └── summarizer.py            # OpenAI GPT-4o-mini summarization (on-demand)
│   ├── notifiers/
│   │   ├── telegram.py              # Telegram notification formatter (pipeline digest)
│   │   ├── telegram_bot.py          # Interactive Telegram bot (command handler + polling)
│   │   └── github_archiver.py       # Push daily snapshots to GitHub via Contents API
│   └── output/                      # Generated digests + archive (gitignored)
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Main app shell — state, filtering, routing
│   │   ├── components/
│   │   │   ├── Header.jsx           # Sticky header — search, pipeline button, IST clock
│   │   │   ├── TabNav.jsx           # Tab navigation with item count badges
│   │   │   ├── TopicFilter.jsx      # Topic filter pills (6 topics)
│   │   │   ├── DateFilter.jsx       # Date/year range filter
│   │   │   ├── PaperCard.jsx        # Paper card with on-demand AI summary button
│   │   │   ├── RepoCard.jsx         # GitHub repo card
│   │   │   ├── NewsCard.jsx         # News/blog article card
│   │   │   ├── MilestoneCard.jsx    # AI milestone timeline card
│   │   │   ├── ReadLaterPanel.jsx   # Saved items manager with notes + export
│   │   │   ├── RAGPanel.jsx         # Ask AI — RAG Q&A chat interface
│   │   │   └── SkeletonCard.jsx     # Loading placeholder
│   │   ├── hooks/
│   │   │   ├── useDigestData.js     # Fetch digest from backend API
│   │   │   ├── useReadLater.js      # Read Later CRUD with localStorage
│   │   │   └── useISTClock.js       # Live IST clock hook
│   │   ├── utils/
│   │   │   ├── classifier.js        # Client-side topic classification (mirrors backend)
│   │   │   ├── formatters.js        # Date, number, text formatting
│   │   │   └── storage.js           # localStorage wrapper
│   │   └── data/
│   │       └── milestones.js        # Curated AI milestones (2017–2025)
│   ├── package.json
│   ├── vite.config.js               # Vite config with API proxy to backend
│   └── tailwind.config.js           # Custom colors, fonts, animations
├── .env.example                     # Environment variable template
├── .gitignore
└── .github/
    └── workflows/
        └── ai_digest.yml            # GitHub Actions — daily pipeline + artifact upload
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/digest` | Returns current digest (from archive or latest snapshot) |
| `GET` | `/api/digest/html` | Returns HTML-formatted digest |
| `GET` | `/api/health` | Health check with archive/scheduler status |
| `POST` | `/api/run` | Trigger pipeline in background |
| `GET` | `/api/run/status` | Poll pipeline run status |
| `POST` | `/api/summarize` | On-demand GPT summary for a single paper |
| `POST` | `/api/ask` | RAG Q&A — keyword search + GPT-4o-mini answer with citations |

---

## How It Works

```
Fetchers (parallel)          Processors             Output
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│ ArXiv            │    │                  │    │ archive.json     │
│ HuggingFace      │───>│ Classify (topics)│───>│ digest_*.json    │
│ Papers With Code │    │ Deduplicate      │    │ digest_*.html    │
│ GitHub Trending  │    │                  │    │                  │
│ Reddit           │    └──────────────────┘    └────────┬─────────┘
│ Blog RSS         │                                     │
└──────────────────┘                            ┌────────┴─────────┐
                                                │ GitHub Archive   │
                                                │ Telegram Notify  │
                                                │ Web Dashboard    │
                                                └──────────────────┘
```

1. **Fetch** — Six fetchers run in parallel via `ThreadPoolExecutor`
2. **Classify** — Each item is scored against keyword patterns for 6 topics (with RAG boost)
3. **Deduplicate** — Removes duplicates by title similarity and URL
4. **Archive** — New items are merged into `archive.json` (incremental, never overwrites)
5. **Report** — JSON and HTML snapshots are generated with timestamps
6. **Distribute** — Pushed to GitHub archive, served to web dashboard, available via Telegram bot

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Tailwind CSS, Vite |
| Backend | Python 3.11, FastAPI, APScheduler |
| AI | OpenAI GPT-4o-mini |
| Notifications | Telegram Bot API (interactive bot + digest notifications) |
| Archival | GitHub Contents API |
| Data | JSON flat files, localStorage |

---

## License

MIT
