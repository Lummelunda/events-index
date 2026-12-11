# One-page report: format

The final report for a deep dive is a Google Doc in this fixed format. Reference example: the Defence inWest 2027 report (linked from `event_screening/tracking.json`). Create it only after the notes pass the ready check in [PLAYBOOK.md](PLAYBOOK.md).

## Rules
- **One page, about 400 words** (a hard limit, not a target to exceed). Cut detail before adding a section; the detail lives in `notes.md`.
- **Honest.** The case against is as concrete as the case for, and it includes what we could not verify.
- **Every claim comes from `notes.md`.** Numbers, names and quotes must match the notes. Attribute single remarks to the person or role that made them (for example "an Armed Forces adviser said", not "the Armed Forces want").
- Plain sentences, no emoji, no bold labels except in the Recommendation list. No "Draft" label in the subtitle.
- Subtitle: `<place>, <dates> · Evidence: Notes`, where "Notes" is a link to `notes.md` on `main` in the public repo (it only opens once the notes are merged to `main`).

## Sections, in this order
1. **Title:** `<Event name> <year>: should we go?`
2. **Subtitle** (as above).
3. **Verdict (confidence: low | medium | high):** the recommendation in two or three sentences, with the main reason and the main doubt.
4. **For:** about four bullets.
5. **Against:** about four bullets.
6. **Recommendation:** three bullets with bold labels: **Who:** (people and days), **Expo and demo:**, **Cost:** (registration, plus travel to be quoted).
7. **Decide by, and open questions:** one short paragraph: the deadline, what would change the answer, and what to ask the organiser.

## Look
Arial. Body 10 pt, title 16 pt bold (heading 1), section headings 11 pt bold (heading 2), subtitle 9 pt grey. Bullets with a small gap between them. Use the real heading and bullet styles, not typed markers.

## How it is made
1. Create the Doc by uploading the HTML below as `text/html` with the Drive connector (it converts to a Google Doc). Title: `<Event> <year>: one-page assessment`.
2. Make later changes **in the same Doc** with the Docs connector so the link stays the same: `replaceAllText` for rewording; `deleteContentRange` for removing a paragraph (do these first, back to front); a link with `updateTextStyle`. Send each batch with the revision id from a fresh read.
3. Read the Doc back and count words. If over about 420, cut.
4. Add the Doc link to the event's entry in `event_screening/tracking.json` as `event_research` (and make sure `research_notes` points at the notes file).

## HTML skeleton
```html
<html><head><meta charset="utf-8"><style>body{font-family:Arial,sans-serif;font-size:10pt;line-height:1.3} h1{font-size:16pt;margin:0 0 2pt} h2{font-size:11pt;margin:9pt 0 2pt} p,li{margin:0 0 2pt} .sub{color:#555;font-size:9pt}</style></head><body>
<h1>EVENT YEAR: should we go?</h1>
<p class="sub">PLACE, DATES · Evidence: Notes</p>
<h2>Verdict (confidence: medium)</h2><p>...</p>
<h2>For</h2><ul><li>...</li></ul>
<h2>Against</h2><ul><li>...</li></ul>
<h2>Recommendation</h2><ul><li><b>Who:</b> ...</li><li><b>Expo and demo:</b> ...</li><li><b>Cost:</b> ...</li></ul>
<h2>Decide by, and open questions</h2><p>...</p>
</body></html>
```
After upload, set the "Notes" word as a link to `https://github.com/Lummelunda/events-index/blob/main/event_research/<event-id>/notes.md`.
