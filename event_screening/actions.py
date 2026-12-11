import json
import os
import re
import sys
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
sys.path.insert(0, str(ROOT / "tracking"))
import tracking  # noqa: E402

EVENTS_JSON = HERE / "events.json"
PROMPT_FILE = HERE / "actions_prompt.md"
OUTPUT_FILE = ROOT / "ACTIONS.md"

VENICE_BASE_URL = "https://api.venice.ai/api/v1"
DEFAULT_MODEL = "deepseek-v4-1-flash-uncensored"


def strip_outer_fence(text: str) -> str:
    cleaned = text.strip()
    match = re.match(r"^```(?:markdown|md)?\s*\n(.*?)\n```$", cleaned, re.DOTALL)
    return match.group(1).strip() if match else cleaned


SCREENING_MD = ROOT / "SCREENING.md"
BODY_FILE = HERE / "actions_body.md"  # the saved briefing text (tables and summary)


def github_slug(text: str) -> str:
    """Approximate GitHub's heading anchor: lowercase, drop punctuation, spaces to hyphens."""
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def heading_anchors() -> dict[str, str]:
    """Map each heading text in SCREENING.md to its anchor (repeated headings get -1, -2 ...)."""
    if not SCREENING_MD.exists():
        return {}
    seen: dict[str, int] = {}
    anchors: dict[str, str] = {}
    for line in SCREENING_MD.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if not m:
            continue
        slug = github_slug(m.group(1))
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        anchors.setdefault(m.group(1), slug if n == 0 else f"{slug}-{n}")
    return anchors


def norm_url(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url.strip().lower()).rstrip("/")


def link_to_screening(body: str, events: list[dict], tracked: dict | None = None) -> str:
    """Point each event link in the tables at its entry in SCREENING.md instead of the event site,
    and add our tracking status to the Action cell of events we follow."""
    anchors = heading_anchors()
    tracked_events = (tracked or {}).get("events", {})
    by_url = {}
    for e in events:
        m = e.get("metadata", {})
        slug = anchors.get(m.get("name") or "Untitled")
        entry = tracked_events.get(e.get("id"))
        if m.get("url") and slug:
            by_url[norm_url(m["url"])] = (slug, tracking.status_label(entry) if entry else None)

    out = []
    for line in body.splitlines():
        if line.lstrip().startswith("|"):
            status = None

            def swap(match: re.Match) -> str:
                nonlocal status
                hit = by_url.get(norm_url(match.group(2)))
                if not hit:
                    return match.group(0)
                status = hit[1]
                return f"[{match.group(1)}](SCREENING.md#{hit[0]})"

            line = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", swap, line)
            if status and line.rstrip().endswith("|"):
                line = line.rstrip()[:-1].rstrip() + f" · *Tracked: {status}* |"
        out.append(line)
    return "\n".join(out)


def bullet_summary_lines(body: str) -> str:
    """Make each line after the closing '---' its own bullet, so they do not run together."""
    head, sep, tail = body.rpartition("\n---")
    if not sep:
        return body
    lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
    lines = [ln if ln.startswith("- ") else f"- {ln}" for ln in lines]
    return head + "\n---\n\n" + "\n".join(lines)


def assemble(events: list[dict], body: str) -> None:
    """Write ACTIONS.md from the saved briefing text plus the live tracking notes (no LLM needed)."""
    today = date.today().isoformat()
    tracked = tracking.load()
    events_by_id = {e["id"]: e for e in events}
    out = f"# Event Actions\n\n<sub>Updated: {today} · {len(events)} active events</sub>\n\n"
    # Deterministic sections from tracking.json (not LLM-generated)
    for section in (
        tracking.open_actions_markdown(tracked, events_by_id),
        tracking.tracked_section(tracked, events_by_id),
    ):
        if section:
            out += section + "\n"
    body = bullet_summary_lines(link_to_screening(body, events, tracked))
    OUTPUT_FILE.write_text(out + body.strip() + "\n", encoding="utf-8")


def main() -> None:
    if not EVENTS_JSON.exists():
        raise FileNotFoundError(f"Missing {EVENTS_JSON}. Run build_view.py first.")
    data = json.loads(EVENTS_JSON.read_text(encoding="utf-8"))
    events = data.get("events", [])

    # --assemble: rebuild ACTIONS.md from the saved briefing, e.g. after tracking.json changed
    if "--assemble" in sys.argv:
        body = BODY_FILE.read_text(encoding="utf-8") if BODY_FILE.exists() else ""
        assemble(events, body)
        print(f"Reassembled {OUTPUT_FILE} from {BODY_FILE.name}")
        return

    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Missing {PROMPT_FILE}.")
    today = date.today().isoformat()

    if not events:
        BODY_FILE.write_text("_No active upcoming events._\n", encoding="utf-8")
        assemble(events, "_No active upcoming events._")
        print(f"Wrote empty {OUTPUT_FILE}")
        return

    api_key = os.environ.get("VENICE_INFERENCE_KEY")
    if not api_key:
        raise RuntimeError("VENICE_INFERENCE_KEY environment variable is not set.")

    model = os.environ.get("VENICE_MODEL", DEFAULT_MODEL)
    system_prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    compact_payload = json.dumps(data, ensure_ascii=False)

    from openai import OpenAI  # imported here so --assemble works without the package

    client = OpenAI(api_key=api_key, base_url=VENICE_BASE_URL)
    response = client.chat.completions.create(
        model=model,
        temperature=0.1,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Today's date: {today}\n\n### EVENTS JSON ###\n{compact_payload}",
            },
        ],
        extra_body={
            "venice_parameters": {
                "include_venice_system_prompt": False,
                "strip_thinking_response": True,
                "enable_web_search": "off",
            }
        },
    )

    body = strip_outer_fence(response.choices[0].message.content or "")
    BODY_FILE.write_text(body + "\n", encoding="utf-8")  # saved so tracking edits can reassemble
    assemble(events, body)
    print(f"Generated {OUTPUT_FILE} ({len(events)} active events)")


if __name__ == "__main__":
    main()
