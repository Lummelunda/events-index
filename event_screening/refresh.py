import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import framework
import verdicts
from firecrawl import Firecrawl
from openai import OpenAI

VENICE_MODEL = os.environ.get("VENICE_MODEL", "deepseek-v4-1-flash-uncensored")
MAX_SUBPAGES = 3
EVERGREEN_RECHECK_DAYS = 90
FALLBACK_RECHECK_DAYS = 45  # upcoming events with no recheck_after are still looked at this often
TRACKING_PARAMS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref"}

HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
ERRORS_FILE = Path(os.environ.get("REFRESH_ERRORS_FILE", str(ROOT / "refresh_errors.txt")))
EVENTS_DIR = HERE / "events"
EVENTS_DIR.mkdir(exist_ok=True)


def get_clients() -> tuple[Firecrawl, OpenAI, str]:
    fc = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
    ai = OpenAI(
        api_key=os.environ["VENICE_INFERENCE_KEY"],
        base_url="https://api.venice.ai/api/v1",
    )
    criteria = (HERE / "criteria.md").read_text(encoding="utf-8")
    return fc, ai, criteria


def normalize_url(raw: str | None) -> str:
    if not raw:
        return ""
    u = urlparse(raw.strip())
    scheme = (u.scheme or "https").lower()
    netloc = u.netloc.lower().removeprefix("www.")
    path = u.path.rstrip("/")
    clean_query = urlencode([
        (k, v) for k, v in parse_qsl(u.query)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS
    ])
    return urlunparse((scheme, netloc, path, "", clean_query, ""))


def normalize_name(name: str | None) -> str:
    if not name:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def slugify(url: str) -> str:
    parsed = urlparse(normalize_url(url) or url)
    raw = f"{parsed.netloc}-{parsed.path}".strip("-")
    slug = re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
    return slug[:75].rstrip("-") or "event"


def extract_year(start: str | None) -> str:
    if start and len(start) >= 4 and start[:4].isdigit():
        return start[:4]
    return "tbd"


def edition_filename(url: str, start: str | None) -> str:
    base = slugify(url)
    year = extract_year(start)
    if base.endswith(f"-{year}"):
        return f"{base}.json"
    return f"{base}-{year}.json"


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


def extract_resolved_urls(scrape_result) -> list[str]:
    meta = getattr(scrape_result, "metadata", None)
    if meta is None:
        return []
    meta_dict = meta.model_dump() if hasattr(meta, "model_dump") else dict(meta)
    candidates = [
        meta_dict.get("sourceURL"),
        meta_dict.get("source_url"),
        meta_dict.get("canonical"),
        meta_dict.get("ogUrl"),
        meta_dict.get("og_url"),
        meta_dict.get("url"),
    ]
    seen, out = set(), []
    for c in candidates:
        norm = normalize_url(c)
        if norm and norm not in seen:
            seen.add(norm)
            out.append(norm)
    return out


def load_existing_events() -> list[dict]:
    records = []
    for p in sorted(EVENTS_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        records.append({"path": p, "id": p.stem, "data": data})
    return records


def _edition_sort_key(rec: dict) -> tuple[str, str]:
    start = rec["data"].get("metadata", {}).get("start") or "9999-99-99"
    return (start, rec["id"])


def find_existing_record(
    existing: list[dict],
    urls: list[str],
    matched_id: str | None = None,
    name: str | None = None,
    start: str | None = None,
) -> dict | None:
    if matched_id:
        for rec in existing:
            if rec["id"] == matched_id:
                return rec

    norm_urls = {normalize_url(u) for u in urls if u}
    base_slugs = {slugify(u) for u in urls if u}
    url_matches = []
    for rec in existing:
        m = rec["data"].get("metadata", {})
        known = {normalize_url(m.get("url", ""))} | {
            normalize_url(a) for a in m.get("aliases", [])
        }
        known.discard("")
        rec_base = re.sub(r"-(?:\d{4}|tbd)$", "", rec["id"])
        if (norm_urls & known) or (rec_base in base_slugs):
            url_matches.append(rec)

    if url_matches:
        # Prefer the latest edition (or TBD) when multiple years exist for one URL
        return max(url_matches, key=_edition_sort_key)

    norm_n = normalize_name(name)
    if norm_n and start:
        for rec in existing:
            m = rec["data"].get("metadata", {})
            if normalize_name(m.get("name")) == norm_n and m.get("start") == start:
                return rec

    return None


def clean_url(raw: str | None) -> str:
    """Pull a plain http(s) URL out of pasted text.

    Handles markdown links such as "[text](https://x.com/y)" and the broken
    "x.com/y](https://x.com/y" you get when copying a link from a chat.
    Returns "" if no URL can be found.
    """
    if not raw:
        return ""
    text = raw.strip()
    m = re.search(r"\]\(\s*(https?://[^\s)]+)", text)
    if m:
        text = m.group(1)
    m = re.search(r"https?://[^\s<>\"')\]]+", text)
    if m:
        return m.group(0).rstrip(".,;")
    bare = text.strip("<>")
    if re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", bare):
        return "https://" + bare.split()[0].rstrip(".,;")
    return ""


def ensure_listed(
    urls_path: Path | None,
    chosen: str,
    known: list[str],
    announce_present: bool = False,
) -> bool:
    """Make sure the event is in urls.txt, once.

    `chosen` is the URL to add (the event's main URL). `known` is every URL
    that belongs to the same event (main URL, aliases, the URL we were given).
    Nothing is added if any line in the list already matches one of them.
    """
    if not urls_path or not chosen:
        return False
    chosen = clean_url(chosen)
    known_norm = {normalize_url(clean_url(u)) for u in [chosen, *known] if u}
    known_norm.discard("")
    lines = urls_path.read_text(encoding="utf-8").splitlines() if urls_path.exists() else []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if normalize_url(clean_url(stripped) or stripped) in known_norm:
            if announce_present:
                print(f"  Already in {urls_path.name}: {stripped}")
            return False
    urls_path.write_text("\n".join([*lines, chosen]).rstrip("\n") + "\n", encoding="utf-8")
    print(f"  Added {chosen} to {urls_path.name} so the Monday batch re-checks it.")
    return True


def load_unique_urls(urls_path: Path) -> list[str]:
    seen: set[str] = set()
    urls: list[str] = []
    cleaned_lines: list[str] = []
    changed = False

    for line in urls_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            cleaned_lines.append(line)
            continue

        cleaned = clean_url(stripped)
        if cleaned and cleaned != stripped:
            stripped = cleaned
            changed = True
        norm = normalize_url(stripped)
        if norm in seen:
            changed = True
            continue

        seen.add(norm)
        urls.append(stripped)
        cleaned_lines.append(stripped)

    if changed:
        urls_path.write_text("\n".join(cleaned_lines) + "\n", encoding="utf-8")
        print(f"Removed duplicate URL(s) from {urls_path}.")

    return urls


def prune_url_from_list(urls_path: Path | None, duplicate_url: str) -> None:
    if not urls_path or not urls_path.exists():
        return
    target = normalize_url(duplicate_url)
    if not target:
        return
    kept = []
    changed = False
    for line in urls_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and normalize_url(stripped) == target:
            changed = True
            continue
        kept.append(line)
    if changed:
        urls_path.write_text("\n".join(kept) + "\n", encoding="utf-8")
        print(f"  Pruned duplicate alias {duplicate_url} from {urls_path}.")


def record_alias(rec: dict, alias_url: str) -> None:
    meta = rec["data"].setdefault("metadata", {})
    primary_norm = normalize_url(meta.get("url"))
    alias_norm = normalize_url(alias_url)
    if not alias_norm or alias_norm == primary_norm:
        return
    aliases = meta.setdefault("aliases", [])
    if all(normalize_url(a) != alias_norm for a in aliases):
        aliases.append(alias_url)
        rec["path"].write_text(
            json.dumps(rec["data"], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )


def filter_candidate_links(base_url: str, links: list[str]) -> list[str]:
    base_host = urlparse(base_url).netloc.lower().removeprefix("www.")
    base_norm = normalize_url(base_url)
    skip_ext = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".css", ".js", ".zip")
    skip_words = ("cookie", "privacy", "terms", "policy", "login", "wp-content", "mailto:", "tel:")

    seen, clean = set(), []
    for link in links or []:
        if not isinstance(link, str) or not link.startswith("http"):
            continue
        link_clean = link.split("#")[0].rstrip("/")
        link_norm = normalize_url(link_clean)
        if not link_norm or link_norm == base_norm or link_norm in seen:
            continue
        parsed = urlparse(link_clean)
        if parsed.netloc.lower().removeprefix("www.") != base_host:
            continue
        lower = link_clean.lower()
        if lower.endswith(skip_ext) or any(w in lower for w in skip_words):
            continue
        seen.add(link_norm)
        clean.append(link_clean)
    return clean[:80]


def pick_subpages(llm: OpenAI, base_url: str, links: list[str]) -> list[str]:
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


def evaluate_event(
    llm: OpenAI,
    criteria: str,
    url: str,
    pages: list[tuple[str, str]],
    existing: dict | None,
    all_existing: list[dict],
) -> dict:
    today = datetime.date.today().isoformat()
    user_msg = f"Today's date: {today}\nSupplied URL: {url}\n\n"
    if existing:
        user_msg += f"Previous JSON record:\n```json\n{json.dumps(framework.baseline(existing), indent=2)}\n```\n\n"

    if all_existing:
        catalog = [
            {
                "id": r["id"],
                "name": r["data"].get("metadata", {}).get("name"),
                "start": r["data"].get("metadata", {}).get("start"),
                "city": r["data"].get("metadata", {}).get("city"),
                "url": r["data"].get("metadata", {}).get("url"),
            }
            for r in all_existing
        ]
        user_msg += (
            "Already-tracked events index (if the scraped page is a subpage, registration portal, "
            "or duplicate listing for one of these exact events, include top-level "
            "\"matched_event_id\": \"<id>\" in your JSON response; otherwise set it to null):\n"
            f"```json\n{json.dumps(catalog, indent=2)}\n```\n\n"
        )

    user_msg += (
        "Scraped pages (cite the exact source URL for each fact; use web search if "
        "ticket fees, full agenda details, or confirmed attendee/exhibitor context are missing):\n\n"
    )
    for page_url, md in pages:
        user_msg += f"=== PAGE: {page_url} ===\n{md[:20000]}\n\n"

    last_error: Exception | None = None
    for attempt in range(1, 4):
        try:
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
                    {"role": "system", "content": criteria},
                    {"role": "user", "content": user_msg},
                ],
            )
            return extract_json(resp.choices[0].message.content)
        except ValueError as e:  # empty or unreadable answer: usually a one-off, so try again
            last_error = e
            print(f"  Attempt {attempt}/3 failed: {e}")
            time.sleep(5)
    raise last_error


def upcoming_recheck_due(existing: dict) -> bool:
    """True if an upcoming (not yet ended) event has reached its recheck date.

    Used to decide whether an unchanged landing page may be trusted. Subpages such as
    /programme or /exhibitors can change while the landing page stays the same, so when an
    event is due we always re-evaluate it, subpages included.
    """
    today = datetime.date.today().isoformat()
    meta = existing.get("metadata", {})
    att = existing.get("attendance", {})

    end_or_start = (meta.get("end") or meta.get("start") or "")[:10]
    if end_or_start and end_or_start < today:
        return False  # past event: the evergreen annual check handles it
    if verdicts.normalize(att.get("verdict")) == verdicts.PASS:
        return False

    recheck = att.get("recheck_after")
    if recheck:
        return recheck <= today
    return _fallback_recheck_due(att)


def _fallback_recheck_due(att: dict) -> bool:
    last_checked = (att.get("last_checked") or "")[:10]
    try:
        due_date = datetime.date.fromisoformat(last_checked) + datetime.timedelta(days=FALLBACK_RECHECK_DAYS)
    except ValueError:
        return True  # never checked or unreadable: check now
    return due_date <= datetime.date.today()


def is_due(existing: dict) -> tuple[bool, str]:
    today_dt = datetime.date.today()
    today = today_dt.isoformat()
    meta = existing.get("metadata", {})
    att = existing.get("attendance", {})

    end_or_start = (meta.get("end") or meta.get("start") or "")[:10]
    if end_or_start and end_or_start < today:
        # Wake up every 90 days in case an evergreen URL announces next year's edition
        last_checked = (att.get("last_checked") or end_or_start)[:10]
        try:
            next_wake = (
                datetime.date.fromisoformat(last_checked)
                + datetime.timedelta(days=EVERGREEN_RECHECK_DAYS)
            ).isoformat()
        except ValueError:
            next_wake = "9999-99-99"
        if today >= next_wake:
            return True, f"evergreen annual check ({EVERGREEN_RECHECK_DAYS}d since {last_checked})"
        return False, f"past event ({end_or_start}); next annual check {next_wake}"

    if verdicts.normalize(att.get("verdict")) == verdicts.PASS:
        return False, f"verdict is {verdicts.PASS}"

    recheck = att.get("recheck_after")
    if not recheck:
        if _fallback_recheck_due(att):
            return True, f"no recheck_after; fallback check ({FALLBACK_RECHECK_DAYS}d since last check)"
        return False, "no recheck_after date; fallback check not yet due"
    if recheck <= today:
        return True, f"due ({recheck})"
    return False, f"not due until {recheck}"


def process_url(
    firecrawl: Firecrawl,
    llm: OpenAI,
    criteria: str,
    url: str,
    force: bool = False,
    urls_path: Path | None = None,
    announce_present: bool = False,
) -> bool:
    url = clean_url(url) or url
    existing_records = load_existing_events()
    matched_rec = find_existing_record(existing_records, [url])
    existing = matched_rec["data"] if matched_rec else None
    if matched_rec:
        m = matched_rec["data"].get("metadata", {})
        ensure_listed(urls_path, m.get("url") or url, [url, m.get("url"), *m.get("aliases", [])], announce_present)

    print(f"Scraping landing page: {url} ...")
    result = firecrawl.scrape(
        url,
        formats=["markdown", "changeTracking", "links"],
        only_main_content=False,
        block_ads=True,
        exclude_tags=["nav", "footer"],
    )

    resolved_urls = extract_resolved_urls(result)
    if not matched_rec and resolved_urls:
        canonical_match = find_existing_record(existing_records, resolved_urls)
        if canonical_match:
            matched_rec = canonical_match
            existing = matched_rec["data"]
            record_alias(matched_rec, url)
            prune_url_from_list(urls_path, url)
            m = matched_rec["data"].get("metadata", {})
            ensure_listed(urls_path, m.get("url") or url, [url, *resolved_urls, m.get("url"), *m.get("aliases", [])], announce_present)
            print(f"  Canonical/redirect matched existing event: {matched_rec['id']}")
            if not force:
                due, reason = is_due(existing)
                if not due:
                    print(f"  Skipping subpages & LLM ({reason}).")
                    return False

    tracking = getattr(result, "changeTracking", None) or getattr(result, "change_tracking", None)
    status = getattr(tracking, "changeStatus", None) or (
        tracking.get("changeStatus") if isinstance(tracking, dict) else "new"
    )
    markdown = getattr(result, "markdown", None) or ""
    links = getattr(result, "links", None) or []
    print(f"  changeStatus = {status} ({len(links)} links found)")

    if status == "same" and matched_rec and not force and upcoming_recheck_due(matched_rec["data"]):
        print("  Landing page unchanged, but recheck is due — re-evaluating including subpages.")
    elif status == "same" and matched_rec and not force:
        matched_rec["data"]["attendance"]["last_checked"] = datetime.date.today().isoformat()
        matched_rec["path"].write_text(
            json.dumps(matched_rec["data"], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print("  Unchanged — skipped subpages & LLM, bumped last_checked.")
        return False

    base_scrape_url = resolved_urls[0] if resolved_urls else url
    pages = [(base_scrape_url, markdown)]
    subpages = pick_subpages(llm, base_scrape_url, links)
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

    record = evaluate_event(llm, criteria, base_scrape_url, pages, existing, existing_records)
    matched_id = record.pop("matched_event_id", None)
    if isinstance(record.get("attendance"), dict) and record["attendance"].get("verdict"):
        record["attendance"]["verdict"] = verdicts.normalize(record["attendance"]["verdict"])
    framework.normalize(record)
    new_meta = record.setdefault("metadata", {})
    new_start = new_meta.get("start")

    final_match = matched_rec or find_existing_record(
        existing_records,
        [url] + resolved_urls,
        matched_id=matched_id,
        name=new_meta.get("name"),
        start=new_start,
    )

    if final_match:
        old_meta = final_match["data"].get("metadata", {})
        primary_url = old_meta.get("url") or new_meta.get("url") or url
        new_meta["url"] = primary_url

        merged_aliases = list(old_meta.get("aliases", []))
        for candidate in [url, *resolved_urls, new_meta.get("url")]:
            norm_c = normalize_url(candidate)
            if norm_c and norm_c != normalize_url(primary_url):
                if all(normalize_url(a) != norm_c for a in merged_aliases):
                    merged_aliases.append(candidate)
        if merged_aliases:
            new_meta["aliases"] = merged_aliases

        if normalize_url(url) != normalize_url(primary_url):
            prune_url_from_list(urls_path, url)

        old_year = extract_year(old_meta.get("start"))
        new_year = extract_year(new_start)
        desired_path = EVENTS_DIR / edition_filename(primary_url, new_start)

        if old_year != "tbd" and new_year != "tbd" and old_year != new_year:
            # New annual edition on an evergreen URL: archive old JSON, write new edition file
            target_path = desired_path
            print(f"  New {new_year} edition detected — archiving {final_match['path'].name}, writing {target_path.name}")
        elif final_match["path"].stem.endswith("-tbd") and desired_path != final_match["path"]:
            # TBD event now has confirmed dates: promote filename from -tbd to -YYYY
            target_path = desired_path
            final_match["path"].unlink()
            print(f"  Promoted {final_match['path'].name} -> {target_path.name}")
        else:
            target_path = final_match["path"]
            print(f"  Updated existing event: {target_path.name}")
    else:
        primary_url = new_meta.get("url") or base_scrape_url
        new_meta["url"] = primary_url
        target_path = EVENTS_DIR / edition_filename(primary_url, new_start)

    target_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  Saved {target_path} (verdict: {record['attendance'].get('verdict')})")
    ensure_listed(
        urls_path,
        new_meta["url"],
        [url, *resolved_urls, new_meta["url"], *new_meta.get("aliases", [])],
        announce_present,
    )
    return True


def process_batch(urls_file: str, limit: int = 10, force: bool = False) -> None:
    firecrawl, llm, criteria = get_clients()
    urls_path = Path(urls_file)
    urls = load_unique_urls(urls_path)
    existing_records = load_existing_events()

    # Prioritize never-seen URLs ahead of already-tracked URLs while preserving order
    unseen_urls: list[str] = []
    known_urls: list[str] = []
    for url in urls:
        if find_existing_record(existing_records, [url]) is None:
            unseen_urls.append(url)
        else:
            known_urls.append(url)
    ordered_urls = unseen_urls + known_urls

    processed = 0
    errors: list[str] = []
    for url in ordered_urls:
        if processed >= limit:
            print(f"Reached batch limit ({limit}). Run again to process remaining URLs.")
            break

        matched_rec = find_existing_record(existing_records, [url])
        if matched_rec and not force:
            due, reason = is_due(matched_rec["data"])
            if not due:
                print(f"Skipping {url} ({reason})")
                continue

        if processed > 0:
            time.sleep(6)  # Pause between events for Firecrawl rate limit

        try:
            did_llm = process_url(firecrawl, llm, criteria, url, force=force, urls_path=urls_path)
            existing_records = load_existing_events()
            if did_llm:
                processed += 1
        except Exception as e:
            print(f"Error processing {url}: {e}")
            errors.append(f"{url}: {type(e).__name__}: {e}")

    print(f"Batch complete: processed {processed} event(s), {len(errors)} error(s).")
    write_errors_file(errors)


def write_errors_file(errors: list[str]) -> None:
    """Write per-URL failures to a file the workflow reads; remove it when there are none."""
    if errors:
        ERRORS_FILE.write_text("\n".join(errors) + "\n", encoding="utf-8")
        print(f"Wrote {len(errors)} error(s) to {ERRORS_FILE}")
    elif ERRORS_FILE.exists():
        ERRORS_FILE.unlink()


def migrate_filenames() -> None:
    """Rename existing events/*.json files to include their start year (zero API calls)."""
    renamed = 0
    for p in sorted(EVENTS_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        meta = data.get("metadata", {})
        url = meta.get("url") or p.stem
        new_name = edition_filename(url, meta.get("start"))
        target = EVENTS_DIR / new_name
        if p != target and not target.exists():
            p.rename(target)
            print(f"Renamed {p.name} -> {target.name}")
            renamed += 1
    print(f"Migration complete: renamed {renamed} file(s).")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python event_screening/refresh.py <event_url> [--force] | --batch [urls.txt] [--limit N] [--force] | --migrate-filenames"
        )

    if sys.argv[1] == "--migrate-filenames":
        migrate_filenames()
        subprocess.run([sys.executable, str(HERE / "build_view.py")], check=True)
        return

    force = "--force" in sys.argv[1:]
    default_urls = HERE / "urls.txt" if (HERE / "urls.txt").exists() else None

    if sys.argv[1] == "--batch":
        urls_file = str(HERE / "urls.txt")
        limit = 10
        args = sys.argv[2:]
        for i, arg in enumerate(args):
            if arg == "--limit" and i + 1 < len(args):
                limit = int(args[i + 1])
            elif not arg.startswith("--") and (i == 0 or args[i - 1] != "--limit"):
                urls_file = arg
        process_batch(urls_file, limit=limit, force=force)
    else:
        firecrawl, llm, criteria = get_clients()
        url = clean_url(sys.argv[1])
        if not url:
            sys.exit(f"Could not find a web address in: {sys.argv[1]!r}")
        process_url(firecrawl, llm, criteria, url, force=force, urls_path=default_urls, announce_present=True)

    subprocess.run([sys.executable, str(HERE / "build_view.py")], check=True)


if __name__ == "__main__":
    main()
