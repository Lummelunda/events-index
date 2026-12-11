import json
import os
import re
import sys
from datetime import date
from pathlib import Path

from openai import OpenAI

HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
sys.path.insert(0, str(ROOT / "tracking"))
import tracking  # noqa: E402

EVENTS_JSON = ROOT / "events.json"
PROMPT_FILE = HERE / "triage_prompt.md"
OUTPUT_FILE = ROOT / "TRIAGE.md"

VENICE_BASE_URL = "https://api.venice.ai/api/v1"
DEFAULT_MODEL = "deepseek-v4-1-flash-uncensored"


def strip_outer_fence(text: str) -> str:
    cleaned = text.strip()
    match = re.match(r"^```(?:markdown|md)?\s*\n(.*?)\n```$", cleaned, re.DOTALL)
    return match.group(1).strip() if match else cleaned


def main() -> None:
    if not EVENTS_JSON.exists():
        raise FileNotFoundError(f"Missing {EVENTS_JSON}. Run build_view.py first.")
    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Missing {PROMPT_FILE}.")

    data = json.loads(EVENTS_JSON.read_text(encoding="utf-8"))
    events = data.get("events", [])
    today = date.today().isoformat()

    header = (
        "# Event Triage\n\n"
        f"<sub>Updated: {today} · {len(events)} active events · "
        "[Full Event Index](README.md) · "
        "[Triage View](https://github.com/Lummelunda/events-index/blob/main/TRIAGE.md)</sub>\n\n"
    )

    # Deterministic section from tracking.json (not LLM-generated)
    open_actions = tracking.open_actions_markdown(
        tracking.load(), {e["id"]: e for e in events}
    )
    if open_actions:
        header += open_actions + "\n"

    if not events:
        OUTPUT_FILE.write_text(
            header + "_No active upcoming events to triage._\n",
            encoding="utf-8",
        )
        print(f"Wrote empty {OUTPUT_FILE}")
        return

    api_key = os.environ.get("VENICE_INFERENCE_KEY")
    if not api_key:
        raise RuntimeError("VENICE_INFERENCE_KEY environment variable is not set.")

    model = os.environ.get("VENICE_MODEL", DEFAULT_MODEL)
    system_prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    compact_payload = json.dumps(data, ensure_ascii=False)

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
    OUTPUT_FILE.write_text(header + body + "\n", encoding="utf-8")
    print(f"Generated {OUTPUT_FILE} ({len(events)} active events)")


if __name__ == "__main__":
    main()
