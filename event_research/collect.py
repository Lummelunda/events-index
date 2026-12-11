"""Collect a whole event site for a deep dive (see PLAYBOOK.md in this folder).

    python event_research/collect.py https://example.org/ --id <event-id> [--max-pages 120]

Run it from anywhere; output goes next to this script.
Polite: honest user agent, obeys robots.txt, 1 request per second, same site only.
Writes event_research/<id>/_raw/ (git-ignored): one .txt per page, downloaded documents
(converted to text with pdftotext when installed), and index.md summarising the run.
"""
import argparse
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

UA = "Mozilla/5.0 (compatible; events-index-deep-dive)"
DOC_EXT = (".pdf", ".docx", ".pptx", ".xlsx", ".doc", ".ppt", ".xls")
SKIP_EXT = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico", ".css", ".js", ".mp4", ".zip", ".xml")
SKIP_PARTS = ("wp-json", "xmlrpc", "/feed", "/comments/", "?replytocom", "/tag/", "/author/", "?p=", "?page_id=", "?attachment_id=")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.text: list[str] = []
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag == "a" and dict(attrs).get("href"):
            self.links.append(dict(attrs)["href"])
        if tag in ("p", "div", "li", "h1", "h2", "h3", "h4", "br", "tr"):
            self.text.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)


def fetch(url: str) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(), r.headers.get("Content-Type", "")


def slug(url: str) -> str:
    p = urllib.parse.urlparse(url)
    return re.sub(r"[^a-zA-Z0-9]+", "-", (p.netloc + p.path).strip("/")).strip("-")[:90] or "home"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--id", required=True, help="event id (file name in events/ without .json)")
    ap.add_argument("--max-pages", type=int, default=120)
    a = ap.parse_args()

    start = a.url if a.url.endswith("/") or "." in a.url.rsplit("/", 1)[-1] else a.url + "/"
    host = urllib.parse.urlparse(start).netloc
    out = Path(__file__).resolve().parent / a.id / "_raw"
    out.mkdir(parents=True, exist_ok=True)

    # Read robots.txt with our own honest user agent (the library default is refused by some sites,
    # which would wrongly read as "everything disallowed"). 404 means no rules; a refusal (401/403)
    # is respected as "do not crawl".
    rp = urllib.robotparser.RobotFileParser()
    try:
        body, _ = fetch(f"{urllib.parse.urlparse(start).scheme}://{host}/robots.txt")
        rp.parse(body.decode("utf-8", errors="ignore").splitlines())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            rp.disallow_all = True
        else:
            rp = None  # 404 and similar: no robots.txt, nothing to obey
    except Exception:
        rp = None

    def norm(u: str) -> str:
        return u.rstrip("/")

    queue, seen = [start], {norm(start)}
    pages, docs, failed, skipped = [], [], [], []
    while queue and len(pages) < a.max_pages:
        url = queue.pop(0)
        if rp and not rp.can_fetch(UA, url):
            skipped.append((url, "robots.txt"))
            continue
        try:
            body, ctype = fetch(url)
        except Exception as e:  # 403, timeouts, TLS errors: record, never work around
            failed.append((url, str(e)))
            continue
        time.sleep(1)
        if "html" not in ctype:
            continue
        p = Page()
        p.feed(body.decode("utf-8", errors="ignore"))
        text = re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", "".join(p.text))).strip()
        (out / f"{slug(url)}.txt").write_text(f"URL: {url}\n\n{text}\n", encoding="utf-8")
        pages.append((url, len(text)))
        for href in p.links:
            link = urllib.parse.urldefrag(urllib.parse.urljoin(url, href))[0]
            lp = urllib.parse.urlparse(link)
            if lp.scheme not in ("http", "https") or norm(link) in seen:
                continue
            low = link.lower().split("?")[0]
            if low.endswith(DOC_EXT):
                seen.add(norm(link))
                docs.append(link)
            elif lp.netloc == host and not low.endswith(SKIP_EXT) and not any(s in link for s in SKIP_PARTS):
                seen.add(norm(link))
                queue.append(link)

    doc_rows = []
    for link in docs:
        name = slug(link)
        try:
            body, _ = fetch(link)
            time.sleep(1)
            path = out / (name + Path(urllib.parse.urlparse(link).path).suffix.lower())
            path.write_bytes(body)
            note = "downloaded"
            if path.suffix == ".pdf":
                r = subprocess.run(["pdftotext", "-layout", str(path), str(path.with_suffix(".txt"))], capture_output=True)
                note += ", text extracted" if r.returncode == 0 else ", pdftotext not available (read by hand)"
            doc_rows.append((link, note))
        except Exception as e:
            failed.append((link, str(e)))

    idx = [f"# Collected from {start}\n", f"{len(pages)} pages, {len(docs)} documents. Cap: {a.max_pages} pages.\n",
           "## Pages"] + [f"- {u} ({n} chars)" for u, n in pages]
    idx += ["\n## Documents"] + ([f"- {u}: {n}" for u, n in doc_rows] or ["- none linked"])
    idx += ["\n## Failed or blocked (not worked around)"] + ([f"- {u}: {e}" for u, e in failed] or ["- none"])
    idx += ["\n## Skipped"] + ([f"- {u}: {why}" for u, why in skipped] or ["- none"])
    if queue:
        idx += [f"\n## Not read (page cap reached): {len(queue)} URLs"] + [f"- {u}" for u in queue[:40]]
    (out / "index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print(f"{len(pages)} pages, {len(docs)} documents, {len(failed)} failed -> {out}/index.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
