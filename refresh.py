import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from firecrawl import Firecrawl
from openai import OpenAI

FIRECRAWL_API_KEY = os.environ["FIRECRAWL_API_KEY"]
VENICE_INFERENCE_KEY = os.environ["VENICE_INFERENCE_KEY"]
VENICE_MODEL = os.environ.get("VENICE_MODEL", "deepseek-v4-1-flash-uncensored")
MAX_SUBPAGES = 3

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
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if match:
        raw = match.group(1)
    else:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        raw = cleaned[start : end + 1] if start != -1 and end != -1 else cleaned
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("RAW MODEL RESPONSE:\n", text[:2000])
        raise


def filter_candidate_links(base_url: str, links: list[str]) -> list[str]:
    base_host = urlparse(base_url).netloc.lower()
    base_norm = base_url.rstrip("/")
    skip_ext = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".css", ".js", ".zip")
    skip_words = ("cookie", "privacy", "terms", "policy", "login", "wp-content", "mailto:", "tel:")

    seen, clean = set(), []
    for link in links or []:
        if not isinstance(link, str) or not link.startswith("http"):
            continue
        link_norm = link.split("#")[0].rstrip("/")
        if not link_norm or link_norm == base_norm or link_norm in seen:
            continue
        parsed = urlparse(link_norm)
        if parsed.netloc.lower() != base_host:
            continue
        lower = link_norm.lower()
        if lower.endswith(skip_ext) or any(w in lower for w in skip_words):
            continue
        seen.add(link_norm)
        clean.append(link_norm)
    return clean[:80]


def pick_subpages(base_url: str, links: list[str]) -> list[str]:
    candidates = filter_candidate_links(base_url, links)
    if not candidates:
        return []

    prompt = (
        f"Event landing page: {base_url}\n"
        f"Select up to {MAX_SUBPAGES} URLs from the list below that are most likely to contain "
        "this edition's (1) conference agenda/programme/speakers, (2) exhibitors/sponsors/partners, "
        "or (3) registration/tickets/matchmaking/access details.\n"
        "Return valid JSON only in the format: {\"urls\": [\"...\"]}.\n"
        "Only pick URLs from the provided list. If none are relevant, return {\"urls\": []}.\n\n"
        "Candidate URLs:\n" + "\n".join(f"- {u}" for u in candidates)
    )

    resp = llm.chat.completions.create(
        model=VENICE_MODEL,
        temperature=0.0,
        response_format={"type": "json_object"},
        extra_body={
            "venice_parameters": {
                "include_venice_system_prompt": False,
                "strip_thinking_response": True,
            }
        },
        messages=[{"role": "user", "content": prompt}],
    )
    picked = extract_json(resp.choices[0].message.content).get("urls", [])
    valid = [u for u in picked if u in candidates]
    return valid[:MAX_SUBPAGES]


def evaluate_event(url: str, pages: list[tuple[str, str]], existing: dict | None) -> dict:
    today = datetime.date.today().isoformat()
    user_msg = f"Today's date: {today}\nSupplied URL: {url}\n\n"
    if existing:
        user_msg += f"Previous JSON record:\n```json\n{json.dumps(existing, indent=2)}\n```\n\n"

    user_msg += (
        "Scraped pages (cite the exact source URL for each fact; use web search if "
        "ticket fees, full agenda details, or confirmed attendee/exhibitor context are missing):\n\n"
    )
    for page_url, md in pages:
        user_msg += f"=== PAGE: {page_url} ===\n{md[:20000]}\n\n"

    resp = llm.chat.completions.create(
        model=VENICE_MODEL,
        temperature=0.1,
        response_format={"type": "json_object"},
        extra_body={
            "venice_parameters": {
                "include_venice_system_prompt": False,
                "strip_thinking_response": True,
                "enable_web_search": "auto",
            }
        },
        messages=[
            {"role": "system", "content": CRITERIA},
            {"role": "user", "content": user_msg},
        ],
    )
    return extract_json(resp.choices[0].message.content)


def is_due(existing: dict) -> tuple[bool, str]:
    recheck = existing.get("attendance", {}).get("recheck_after")
    if not recheck:
        return False, "no recheck_after date"
    today = datetime.date.today().isoformat()
    if recheck <= today:
        return True, f"due ({recheck})"
    return False, f"not due until {recheck}"


def process_url(url: str, force: bool = False) -> None:
    path = EVENTS_DIR / f"{slugify(url)}.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    print(f"Scraping landing page: {url} ...")
    result = firecrawl.scrape(
        url,
        formats=["markdown", "changeTracking", "links"],
        only_main_content=True,
        block_ads=True,
        exclude_tags=["nav", "footer"],
    )

    tracking = getattr(result, "changeTracking", None) or getattr(result, "change_tracking", None)
    status = getattr(tracking, "changeStatus", None) or (
        tracking.get("changeStatus") if isinstance(tracking, dict) else "new"
    )
    markdown = getattr(result, "markdown", None) or ""
    links = getattr(result, "links", None) or []
    print(f"  changeStatus = {status} ({len(links)} links found)")

    if status == "same" and existing and not force:
        existing["attendance"]["last_checked"] = datetime.date.today().isoformat()
        path.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("  Unchanged — skipped subpages & LLM, bumped last_checked.")
        return

    pages = [(url, markdown)]
    subpages = pick_subpages(url, links)
    print(f"  Selected subpages ({len(subpages)}): {subpages}")

    for sub_url in subpages:
        time.sleep(6)  # Respect Firecrawl Free-tier rate limit (10 req/min)
        try:
            print(f"  Scraping subpage: {sub_url} ...")
            sub_res = firecrawl.scrape(
                sub_url,
                formats=["markdown"],
                only_main_content=True,
                block_ads=True,
                exclude_tags=["nav", "footer"],
            )
            sub_md = getattr(sub_res, "markdown", None) or ""
            if sub_md:
                pages.append((sub_url, sub_md))
        except Exception as e:
            print(f"  Warning: failed to scrape {sub_url}: {e}")

    record = evaluate_event(url, pages, existing)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  Saved {path} (verdict: {record['attendance'].get('verdict')})")


def process_batch(urls_file: str, limit: int = 10, force: bool = False) -> None:
    lines = Path(urls_file).read_text(encoding="utf-8").splitlines()
    urls = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]

    processed = 0
    for url in urls:
        if processed >= limit:
            print(f"Reached batch limit ({limit}). Run again to process remaining URLs.")
            break

        path = EVENTS_DIR / f"{slugify(url)}.json"
        if path.exists() and not force:
            existing = json.loads(path.read_text(encoding="utf-8"))
            due, reason = is_due(existing)
            if not due:
                print(f"Skipping {url} ({reason})")
                continue

        if processed > 0:
            time.sleep(6)  # Pause between events for Firecrawl rate limit

        try:
            process_url(url, force=force)
            processed += 1
        except Exception as e:
            print(f"Error processing {url}: {e}")

    print(f"Batch complete: processed {processed} event(s).")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python refresh.py <event_url> [--force] | --batch [urls.txt] [--limit N] [--force]")

    force = "--force" in sys.argv[1:]

    if sys.argv[1] == "--batch":
        urls_file = "urls.txt"
        limit = 10
        args = sys.argv[2:]
        for i, arg in enumerate(args):
            if arg == "--limit" and i + 1 < len(args):
                limit = int(args[i + 1])
            elif not arg.startswith("--") and (i == 0 or args[i - 1] != "--limit"):
                urls_file = arg
        process_batch(urls_file, limit=limit, force=force)
    else:
        url = sys.argv[1].strip()
        process_url(url, force=force)

    subprocess.run([sys.executable, "build_view.py"], check=True)


if __name__ == "__main__":
    main()
