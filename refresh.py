import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

from firecrawl import Firecrawl
from openai import OpenAI

FIRECRAWL_API_KEY = os.environ["FIRECRAWL_API_KEY"]
VENICE_INFERENCE_KEY = os.environ["VENICE_INFERENCE_KEY"]
VENICE_MODEL = os.environ.get("VENICE_MODEL", "deepseek-v4-1-flash-uncensored")

firecrawl = Firecrawl(api_key=FIRECRAWL_API_KEY)
llm = OpenAI(
    api_key=VENICE_INFERENCE_KEY,
    base_url="https://api.venice.ai/api/v1",
)

CRITERIA = Path("criteria.md").read_text(encoding="utf-8")
EVENTS_DIR = Path("events")
EVENTS_DIR.mkdir(exist_ok=True)


def slugify(url: str) -> str:
    parsed = urlparse(url)
    raw = f"{parsed.netloc}-{parsed.path}".strip("-")
    slug = re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
    return slug[:80] or "event"


def extract_json(text: str | None) -> dict:
    if not text:
        raise ValueError("Model returned empty content.")
    # Remove any <think>...</think> blocks if present
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    # Extract from fenced code block if present
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if match:
        raw = match.group(1)
    else:
        # Fallback: slice from first '{' to last '}'
        start, end = cleaned.find("{"), cleaned.rfind("}")
        raw = cleaned[start : end + 1] if start != -1 and end != -1 else cleaned
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("RAW MODEL RESPONSE:\n", text[:2000])
        raise


def evaluate_event(url: str, markdown: str, existing: dict | None) -> dict:
    today = datetime.date.today().isoformat()
    user_msg = (
        f"Today's date: {today}\n"
        f"Supplied URL: {url}\n\n"
    )
    if existing:
        user_msg += f"Previous JSON record:\n```json\n{json.dumps(existing, indent=2)}\n```\n\n"
    user_msg += f"Scraped page content (Markdown):\n\n{markdown[:40000]}"

    resp = llm.chat.completions.create(
        model=VENICE_MODEL,
        temperature=0.1,
        response_format={"type": "json_object"},
        extra_body={
            "venice_parameters": {
                "include_venice_system_prompt": False,
                "strip_thinking_response": True,
            }
        },
        messages=[
            {"role": "system", "content": CRITERIA},
            {"role": "user", "content": user_msg},
        ],
    )
    return extract_json(resp.choices[0].message.content)


def process_url(url: str, force: bool = False) -> None:
    path = EVENTS_DIR / f"{slugify(url)}.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    print(f"Scraping {url} ...")
    result = firecrawl.scrape(
        url,
        formats=["markdown", "changeTracking"],
        only_main_content=True,
    )

    tracking = getattr(result, "changeTracking", None) or getattr(result, "change_tracking", None)
    status = getattr(tracking, "changeStatus", None) or (
        tracking.get("changeStatus") if isinstance(tracking, dict) else "new"
    )
    markdown = getattr(result, "markdown", None) or ""
    print(f"  changeStatus = {status}")

    if status == "same" and existing and not force:
        existing["attendance"]["last_checked"] = datetime.date.today().isoformat()
        path.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("  Unchanged — skipped LLM, bumped last_checked.")
        return

    record = evaluate_event(url, markdown, existing)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  Saved {path} (verdict: {record['attendance'].get('verdict')})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python refresh.py <event_url> [--force]")
    url = sys.argv[1].strip()
    force = "--force" in sys.argv[2:]
    process_url(url, force=force)
    subprocess.run([sys.executable, "build_view.py"], check=True)


if __name__ == "__main__":
    main()
