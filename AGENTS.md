# AGENTS.md — operating manual for an AI agent or program

You are holding **the Makka Phone video checklist**, the standard every Makka Phone video is measured
against from the first line of the script to publishing. This repository is that checklist, not a
summary and not a variant of it: same stages, same sections, same order, same item numbers, same
wording.

Read this file top to bottom before you check anything. Then load the data.

- Data: `data/checklist.json` (shape: `schema/checklist.schema.json`, mirror: `data/checklist.yaml`)
- Human docs: `README.md`, `docs/` (one document per stage), `GLOSSARY.md`
- Source of truth: <https://files.instinct.com/ubjqwt45icd5> — the repo is generated from it

## 0. Read in this order

A model that is handed a script and this repository should open these in this sequence. Each step
answers a question the next one needs.

1. `START_HERE.md` — the one-line entry: you have a script, this is where you start.
2. **This file** — the rules: six stages, two gates, priorities, result vocabulary, what never changes.
3. `production/README.md` — the production layer: what to make from a script, the input and output
   contract, the first response to give back, and the two hard stops (a real asset is missing, or a
   commercial fact is unverified).
4. `production/IDENTITY.md` + `production/assets.json` — Maared and the recurring customers, the shop,
   the logo, the colours, the fonts, the end card. **Open the image files themselves**, not only their
   names; a prompt written from a file name produces a different person.
5. `production/WORKFLOW.md`, then `production/episode.template.json` and `production/EXAMPLE.md` — the
   stage-by-stage contract and one script worked from storyboard to shots.
6. `production/PROMPTS.md`, `production/VOICE.md`, `production/LESSONS.md` — the prompts that are
   already proven, the voice and dialect rules, and the mistakes that were already paid for.
7. `data/checklist.json` + `docs/constants.md` + `docs/automated-gates.md`, then the run sheet of the
   stage you are in (`python3 tools/qc.py run-sheet --stage N`). This is the check the delivery is
   measured against, and the last word on every brand constant.

`production/` tells you what to make and how to hand it off. It never restates, replaces or softens an
item: where a production file and the current checklist disagree, the checklist wins.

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
| 3 | الصوت | Voice | 18 | Loudness, peak, clipping, first sound and banned words are measured automatically; the full audio layer (N82) is closed by hand before subtitles are timed |
| 4 | النص والجرافيك | Text and graphics | 40 | Text and pacing items are measured on the assembled reel; the rough cut does not go to export until its P0 items pass |
| 5 | التصدير | Export | 29 | Export gate: 11 automated items on the final file; a P0 FAIL means a new export, not an edit |
| 6 | النشر | Publishing | 11 | Islam approves this exact version (item ٧٠) before any scheduling; any publish step with ban risk (٧٧) goes back to him |

Stage documents, each in the checklist's own order and numbering: `docs/stage-1-script.md` …
`docs/stage-6-publish.md`. Sections inside a stage keep the page's order; `data/checklist.json` keeps
that order in `seq` (1…232) and in each stage's `sections` list.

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
29 بند · 15 آلي · جيل 34

## التصدير النهائي (29)
[ ] 58         P0 · آلي — مقاس مطابق للمصدر بحد أدنى ٧٢٠‎×‎١٢٨٠ وممنوع التكبير، معدل إطارات ثابت ومطابق للمصدر، H.264، yuv420p، AAC — مقاس بـ ffprobe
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

The page is private, so syncing requires an authorized export of it. Use an export named
`page-export.json` from the owner. `data/checklist.json` → `meta` carries
`generation`, `generated_at`, `source_url` and `content_sha256`, so drift is visible at a glance. A
sync keeps the authored parts (stage notes, gate tools, glossary, constants) and re-reads every item
from the page.

## 10. If something does not add up

- An item you cannot measure: record `SKIP` with the reason, never PASS.
- A missing reference: the item still gets a result; `docs/references.md` says where assets belong.
- Data that fails `validate`: stop and report it; do not hand-edit the JSON to make it pass.
- A conflict between this file and `data/checklist.json`: the data wins, because it is the page.

## 11. The production layer (`production/`)

The checklist measures a video. `production/` is how the video gets made from a script, and it is the
part a general model needs most: identity, references, prompts, voice, an episode file, and a worked
example.

| File | What it settles |
|---|---|
| `production/README.md` | The entry, the input and output contract, and the first response to return |
| `production/IDENTITY.md` | Maared, the recurring customers, the shop, the logo, colours and fonts, with the rules that keep them consistent |
| `production/assets.json` | Every reference image and font with bytes, sha256 and dimensions, so a model can tell whether it has the real file |
| `production/WORKFLOW.md` | Script → storyboard → shots → voice → edit → QC → publication, with the acceptance and the output of each stage |
| `production/PROMPTS.md` | Ready prompts per shot type, with the negative list |
| `production/VOICE.md` | Voice, dialect, pacing and the words that must not be said |
| `production/LESSONS.md` | Mistakes already made, and the rule each one produced |
| `production/episode.template.json` | The episode file: a model fills it before generating anything |
| `production/episode.example.json` | A filled episode file, `PLAN_ONLY`, four shots, that passes `production/verify.py` |
| `production/EXAMPLE.md` | The same script worked by hand: plan, storyboard, prompts, voice, edit, QC |
| `production/verify.py` | Checks the assets exist and match `assets.json`, the links resolve, and the example validates. Python 3 standard library only |

### What the production layer must never produce

- **Generated Arabic text inside a shot.** Text in frame is set, not generated: the words come from the
  approved script, and the model does not invent Arabic to fill a frame. Generated letterforms are a
  defect, not a style.
- **Unsupported claims.** A feature, a benefit or a comparison that the script and the approved material
  do not carry is not added to make a shot work.
- **Fabricated numbers or prices.** No price, discount, quantity or date that is not confirmed by Islam.
  A number that cannot be confirmed is removed from the draft and held, not guessed.
- **A phone number from memory.** The contact comes from `docs/constants.md` and `data/checklist.json`,
  never from a model's recall.
- **Any mention of an InstaPay fee.** No fee, no commission, no percentage on any transfer.
- **«مجاني» or free** unless the thing is genuinely free; otherwise it is not said at all.
- **Currency, exchange-rate or dollar talk.** Prices are said the way Makka Phone says them; no
  conversion and no dollar framing.

### Film examples currently in the repo

The direction references are stills from **الوشوشة** and stills from **Epic**, the two films that were
actually published. More film examples will be added after they are released; this repository says so
on purpose, so a model does not treat the current set as the whole style.

`الكارت مستني دوره` is **not** released. It is not in this repository and must not be used as a
reference or an example until it has been published and reviewed.
