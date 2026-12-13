# AGENTS.md — operating manual for an AI agent or program

You are holding **the Makka Phone video checklist**, the standard every Makka Phone video is measured
against from the first line of the script to publishing. This repository is that checklist, not a
summary and not a variant of it: same stages, same sections, same order, same item numbers, same
wording.

Read this file top to bottom before you check anything. Then load the data.

- Data: `data/checklist.json` (shape: `schema/checklist.schema.json`, mirror: `data/checklist.yaml`)
- Human docs: `README.md`, `docs/` (one document per stage), `GLOSSARY.md`
- Source of truth: <https://files.instinct.com/ubjqwt45icd5> — the repo is generated from it

## 1. The two hard rules

1. **The Arabic item text is the only wording of an item.** `text` is the item, `detail` is how it is
   measured. Do not translate, paraphrase, shorten, renumber, reorder or rename them, and do not add
   or drop items. If an item seems wrong or missing, the fix happens on the live page, then the repo
   is synced. The English in this repo is packaging only (field names, this file, the glossary, CLI
   help) and never replaces an item.
2. **No stage starts before the previous stage's gate passes.** Six stages, in order. If stage N is
   not closed, stage N+1 has not started, whatever the file looks like.

## 2. The six stages, in order, with their gates

| # | Stage (Arabic) | Stage | Items | Gate |
|---|---|---|---|---|
| 1 | السكريبت | Script | 49 | Islam approves the hook, ending and cover stills (item ٩) before any credit is spent; every P0 in the stage is PASS or logged «مش مفحوص» with its reason |
| 2 | التوليد والتصوير | Generation and filming | 72 | Clip gate: the automated items that sit in this stage are measured on each clip before the next clip is generated; a P0 FAIL stops generation |
| 3 | الصوت | Voice | 17 | Loudness, peak, clipping, first sound and banned words are measured automatically; the full audio layer (N82) is closed by hand before subtitles are timed |
| 4 | النص والجرافيك | Text and graphics | 39 | Text and pacing items are measured on the assembled reel; the rough cut does not go to export until its P0 items pass |
| 5 | التصدير | Export | 29 | Export gate: 11 automated items on the final file; a P0 FAIL means a new export, not an edit |
| 6 | النشر | Publishing | 10 | Islam approves this exact version (item ٧٠) before any scheduling; any publish step with ban risk (٧٧) goes back to him |

Stage documents, each in the checklist's own order and numbering: `docs/stage-1-script.md` …
`docs/stage-6-publish.md`. Sections inside a stage keep the page's order; `data/checklist.json` keeps
that order in `seq` (1…229) and in each stage's `sections` list.

## 3. Priorities, and what each one blocks

| | Meaning | What it blocks |
|---|---|---|
| `P0` | blocks publishing | The video does not go out. A P0 that fails, or a P0 that was never checked, stops delivery. |
| `P1` | fix before delivery | Fix it before the video is handed over if it can be fixed. It does not block publishing on its own. |
| `P2` | note | Carries over to the next video. Nothing is blocked. |

A P0 is never satisfied by being "probably fine": it is PASS, or it is «مش مفحوص» with a written
reason, and a video with an unchecked P0 is not published (item N135).

## 4. Results: PASS, FAIL, SKIP, FLAG

- **PASS** — the measurement or the review matched the limit.
- **FAIL** — it fell outside the limit. A P0 FAIL stops delivery.
- **SKIP** — same thing as «مش مفحوص»: the item was not checked, and why is written down (missing
  reference, missing file, no time left). It never counts as PASS and never closes a stage. The CLI
  accepts `SKIP` and `NOT-CHECKED` and requires `--note` for both.
- **FLAG** — a human-review marker, not an automated verdict. Exactly one item produces it: `N3`
  (spoken words against the approved script). A FLAG is resolved by a person, not by a tool.

## 5. How to run a check

Nothing to install. Python 3.8+ and the standard library.

```bash
python3 tools/qc.py validate                     # data is well formed and matches the schema
python3 tools/qc.py stats                        # counts and the page generation
python3 tools/qc.py run-sheet --stage 3          # the stage's items, in the checklist's order
python3 tools/qc.py run-sheet --gate clip        # the 17 automated clip checks
python3 tools/qc.py check-item --id N44          # one item: text, detail, gate, tool, allowed results
python3 tools/qc.py check-item --id N44 --result FAIL --note "…" --out results.jsonl
python3 tools/qc.py run-sheet --stage 5 --results results.jsonl --json
```

Every command takes `--json`. The run sheet is the checklist's own order and shape: stage → sections
in page order → items in page order, each line carrying the item number, its priority, whether it is
measured by a tool or by eye, and the Arabic text unchanged.

## 6. Recording a result for an item

One JSON line per item, appended as you go (`--out results.jsonl`):

```json
{"id":"N10","key":"dead-air","result":"FAIL","note":"silencedetect: 0.9s at 00:00:18","generation":29,"content_sha256":"e7e05b5e…"}
```

- `result` is one of `PASS`, `FAIL`, `SKIP`, `NOT-CHECKED`, `FLAG`.
- A `FAIL`, `SKIP` or `NOT-CHECKED` needs a `note` saying what was measured or why it was skipped.
- Keep `generation` and `content_sha256` with the run: they pin the result to this exact checklist.
  If the page moves on, old results still point at the item they were measured against.
- 28 items are automated (`automated: true`, `gate: "clip"` or `"export"`). They carry a `tool`
  string in `data/checklist.json` → `gates.<gate>.items[].tool`, which names the command that
  measures them; the limit is in the item's own `detail`.

## 7. Worked example — stage 5 (export), end to end

```bash
$ python3 tools/qc.py run-sheet --stage 5
RUN SHEET · المرحلة ٥ من ٦ — التصدير
29 بند · 15 آلي · جيل 29

## التصدير النهائي (29)
[ ] 58         P0 · آلي — ١٠٨٠‎×‎١٩٢٠، ٣٠ إطار، H.264، yuv420p، AAC — مقاس بـ ffprobe
[ ] 59         P1 · بالعين — اسم الملف ورقم النسخة ثابتين
…
```

Measure, then record each result. The filled sheet for this stage is in
`examples/run-sheet-stage-5-export.example.md`; it is an illustrative run, not a real video report.
With results attached, the same command prints the verdicts and the blocking list:

```bash
$ python3 tools/qc.py run-sheet --stage 5 --results examples/stage-5-export.results.example.json
…
## النتيجة: FAIL=1 · PASS=26 · SKIP=2
P0 مفتوحة أو فاشلة: مفيش
```

Read that last line before anything else: if a P0 is listed there, the video is not deliverable. In
the example the single FAIL is `N10` (P1, a 0.9s silence), and `68` and `N78` are SKIP with reasons,
so the stage can close once the silence is fixed.

## 8. What may never be changed

- Item `text` and `detail`: verbatim Arabic, no edits, no translation, no rewording.
- Item numbers: `58`, `N100` … are permanent. A removed number is never reused.
- Order: stages 1→6, sections in the order the page lists them, items in the order inside each
  section. `seq` is that order.
- Priorities and gate membership: they come from the page. Do not promote or demote an item.
- The two gates and their membership: clip 17 items, export 11 items.

Everything in `data/checklist.yaml`, `docs/`, `GLOSSARY.md` and `examples/*.md` is generated by
`tools/qc.py build`. Editing them by hand is lost on the next build; `python3 tools/qc.py build --check`
fails when they drift.

## 9. Keeping it current

The live page is the source of truth; the repo follows it.

```bash
python3 tools/sync.py --from page-export.json   # page export → data → rebuild docs
python3 tools/sync.py --check --from page-export.json   # exit 2 when the repo is behind
```

The page is private, so a sync needs an export of it (the platform's own file reader produces one) or
`INSTINCT_FILES_TOKEN` with `--api --file-id ubjqwt45icd5`. `data/checklist.json` → `meta` carries
`generation`, `generated_at`, `source_url` and `content_sha256`, so drift is visible at a glance. A
sync keeps the authored parts (stage notes, gate tools, glossary, constants) and re-reads every item
from the page.

## 10. If something does not add up

- An item you cannot measure: record `SKIP` with the reason, never PASS.
- A missing reference: the item still gets a result; `docs/references.md` says where assets belong.
- Data that fails `validate`: stop and report it; do not hand-edit the JSON to make it pass.
- A conflict between this file and `data/checklist.json`: the data wins, because it is the page.
