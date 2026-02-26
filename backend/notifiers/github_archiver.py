"""Push daily digest snapshots to a GitHub repository via the Contents API.

Pushes:
  digests/YYYY-MM-DD.json     — daily JSON snapshot
  digests/YYYY-MM-DD.html     — daily HTML report
  latest/archive.json         — full running archive
  README.md                   — auto-updated index

Each commit message includes the IST date and time.
"""

import base64
import json
import logging
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

IST = timezone(timedelta(hours=5, minutes=30))
ARCHIVE_PATH = Path(__file__).resolve().parent.parent / "output" / "archive.json"


def _ist_now() -> datetime:
    return datetime.now(IST)


def _push_file(
    headers: dict, api_base: str, local_path: str, remote_path: str, commit_msg: str
) -> bool:
    try:
        with open(local_path, "rb") as f:
            content = base64.b64encode(f.read()).decode("ascii")

        url = f"{api_base}/{remote_path}"
        sha = None
        try:
            existing = requests.get(url, headers=headers, timeout=15)
            if existing.status_code == 200:
                sha = existing.json().get("sha")
        except Exception:
            pass

        payload = {"message": commit_msg, "content": content}
        if sha:
            payload["sha"] = sha

        resp = requests.put(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        logger.info("Pushed %s -> %s", local_path, remote_path)
        return True
    except Exception as e:
        logger.error("Failed to push %s: %s", remote_path, e)
        return False


def _generate_readme(repo: str, headers: dict, api_base: str, date_str: str, ist_str: str) -> None:
    """Update the repo README with a list of available digests."""
    try:
        url = f"{api_base}/digests"
        resp = requests.get(url, headers=headers, timeout=15)
        files = []
        if resp.ok:
            for item in resp.json():
                name = item.get("name", "")
                if name.endswith(".json"):
                    files.append(name.replace(".json", ""))
        files.sort(reverse=True)

        lines = [
            "# AI Daily Digest Archive",
            "",
            f"> Auto-updated by the AI Daily Digest pipeline",
            f"> Last update: **{date_str}** at **{ist_str} IST**",
            "",
            f"## Digests ({len(files)} days)",
            "",
            "| Date | JSON | HTML |",
            "|------|------|------|",
        ]
        for d in files[:60]:
            lines.append(f"| {d} | [JSON](digests/{d}.json) | [HTML](digests/{d}.html) |")
        if len(files) > 60:
            lines.append(f"| ... | *{len(files) - 60} older digests* | |")
        lines.append("")
        lines.append("---")
        lines.append(f"*Pipeline runs daily at 8:00 PM IST. Repository: [{repo}](https://github.com/{repo})*")
        lines.append("")

        readme_content = "\n".join(lines)
        encoded = base64.b64encode(readme_content.encode()).decode("ascii")
        readme_url = f"{api_base}/README.md"

        sha = None
        try:
            existing = requests.get(readme_url, headers=headers, timeout=15)
            if existing.ok:
                sha = existing.json().get("sha")
        except Exception:
            pass

        payload = {
            "message": f"Update README — {date_str} {ist_str} IST",
            "content": encoded,
        }
        if sha:
            payload["sha"] = sha

        requests.put(readme_url, headers=headers, json=payload, timeout=30)
        logger.info("Updated README.md")
    except Exception as e:
        logger.warning("README update failed (non-critical): %s", e)


def push_to_github(json_path: str | None, html_path: str | None) -> bool:
    """Push daily digest files to the configured GitHub archive repo.

    Requires GITHUB_TOKEN and GITHUB_ARCHIVE_REPO env vars.
    Returns True if at least one file was pushed.
    """
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_ARCHIVE_REPO")

    if not token or not repo:
        logger.info("GitHub archival skipped — GITHUB_TOKEN or GITHUB_ARCHIVE_REPO not set")
        return False

    now = _ist_now()
    date_str = now.strftime("%Y-%m-%d")
    ist_str = now.strftime("%I:%M %p")
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }
    api_base = f"https://api.github.com/repos/{repo}/contents"
    pushed = False

    commit_msg = f"Digest update: {date_str} at {ist_str} IST"

    if json_path:
        if _push_file(headers, api_base, json_path, f"digests/{date_str}.json", commit_msg):
            pushed = True

    if html_path:
        if _push_file(headers, api_base, html_path, f"digests/{date_str}.html", commit_msg):
            pushed = True

    if ARCHIVE_PATH.exists():
        archive_msg = f"Archive snapshot: {date_str} at {ist_str} IST"
        if _push_file(headers, api_base, str(ARCHIVE_PATH), "latest/archive.json", archive_msg):
            pushed = True

    if pushed:
        _generate_readme(repo, headers, api_base, date_str, ist_str)

    return pushed


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    push_to_github(None, None)
