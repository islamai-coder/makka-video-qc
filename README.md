# معيار فيديوهات مكة فون من السكريبت للنشر

**Makka Phone video QC standard** — ٢٣٢ بند في ١٧ قسم و٦ مراحل، لكل بند درجة (P0/P1/P2) وبوابة.
الصفحة الحية هي المصدر: <https://files.instinct.com/ubjqwt45icd5> · الجيل **33** · ١٣ ديسمبر ٢٠٢٦ · إصدار الريبو **29.4.0**.

| | |
|---|---|
| البنود | ٢٣٢ |
| الأقسام | ١٧ |
| المراحل | ٦ |
| الدرجات | P0 = ١٠٩ · P1 = ٩٤ · P2 = ١٨ · بند واحد FLAG |
| البوابات الآلية | ٢٨ بند (١٧ على الكليب + ١١ على التصدير) |
| الترخيص | محتوى مكة فون، كل الحقوق محفوظة — شوف [LICENSE](LICENSE) |

## إيه ده

دي مش قايمة بتتسلّم لحد يشتغل بيها. دي المعيار اللي بيتشغّل على كل فيديو مكة فون، من أول سطر في السكريبت لآخر خطوة في النشر، عشان الشغل يمشي على قاعدة واحدة كل مرة. القايمة اتولدت من أخطاء حصلت في شغل حقيقي، وكل عيب جديد بيتحول بند.

الريبو ده هو القايمة نفسها، مش نسخة معدّلة منها: نفس المراحل، ونفس الأقسام، ونفس الترتيب، ونفس أرقام البنود، ونفس الصياغة العربية. أي برنامج أو وكيل ذكاء اصطناعي ياخده يلاقي كل بند بنصه وتفصيله ودرجته وبوابته.

**نص البند بالعربي هو الصياغة الوحيدة.** مفيش نسخة إنجليزية من نص أي بند، ومفيش تلخيص ولا إعادة صياغة. الإنجليزي في الريبو ده تغليف بس: أسماء الحقول، و`README.md`، و`AGENTS.md`، و`GLOSSARY.md`، ومساعدة الأوامر.

**النتائج مش هنا.** الريبو بيحمل المعيار نفسه، مش نتيجة فيديو معين. تقرير كل فيديو بيتكتب وقت الفحص ويذكر المرحلة اللي وقف عندها والبنود اللي اتفحصت وأي بند «مش مفحوص» وسببه.

## اللي في الريبو

```
README.md                     الملف ده
START_HERE.md                 أول سطر: معاك سكريبت؟ اقرأ إيه وبأي ترتيب
AGENTS.md                     دليل تشغيل كامل لأي وكيل أو برنامج: المراحل والبوابات والدرجات والنتايج ومثال شغال
llms.txt                      مؤشر قصير بيوصل لـAGENTS.md والبيانات
QUICKSTART.md                 من نص فاضي لورقة شغل: Linux وmacOS وWindows
GLOSSARY.md                   كل مصطلح في القايمة مرة واحدة، عربي وإنجليزي
CHANGELOG.md                  سجل النسخ: أول سطر آخر نسخة
CONTRIBUTING.md               إزاي البند يتضاف وإزاي القايمة تتزامن
CODE_STANDARDS.md             قواعد كتابة الكود في الريبو (ponytail): أقل كود كامل يشتغل، من غير تقليم الفاليديشن
LICENSE                       الترخيص
VERSION                       29.4.2
schema/checklist.schema.json  مخطط بيانات data/checklist.json
data/checklist.json           البيانات الكاملة: ٢٣٢ بند + المراحل + الأقسام + البوابات + المصطلحات + الثوابت
data/checklist.yaml           نفس البيانات بصيغة YAML لأي أداة
docs/stage-1-script.md        المرحلة ١ — السكريبت (٤٩ بند)
docs/stage-2-generation-filming.md   المرحلة ٢ — التوليد والتصوير (٧٢ بند)
docs/stage-3-voice.md         المرحلة ٣ — الصوت (١٨ بند)
docs/stage-4-text-graphics.md المرحلة ٤ — النص والجرافيك (٤٠ بند)
docs/stage-5-export.md        المرحلة ٥ — التصدير (٢٩ بند)
docs/stage-6-publish.md       المرحلة ٦ — النشر (١١ بند)
docs/automated-gates.md       الـ٢٨ بند الآلي: الحد، والقياس، وأداة كل بند
docs/references.md            أماكن المرجعيات: فين كل أصل
docs/constants.md             الثوابت اللي ما تتغيرش (اللوجو، السبتايتل، الكارت، المنطقة الآمنة)
docs/appendix.md              ملحق: بنود الملحمة التاريخية
examples/run-sheet-stage-5-export.example.md   ورقة شغل مليانة للمرحلة ٥ (مثال توضيحي)
examples/stage-5-export.results.example.json   ملف النتايج اللي بتتولد منه
production/README.md          طبقة الإنتاج: السكريبت → خطة → ستوري بورد → لقطات → صوت → مونتاج → فحص → نشر، بمرجعيات المحل والشخصيات
tools/qc.py                   فحص البيانات، وورقة شغل، وتسجيل نتيجة بند، وتوليد الوثائق
tools/sync.py                 مزامنة الريبو مع الصفحة الحية
tools/changelog.py            سجل تغييرات مربوط بالهاش: كل تعديل بيتسجل، والفحص بيكشف التحريف
data/changelog.jsonl          السجل نفسه: مدخل واحد لكل تعديل، مربوط بهاش اللي قبله
.github/workflows/validate.yml  بيتحقق ويعيد التوليد على كل push
```

## طبقة الإنتاج

القايمة دي بتقيس الفيديو. طبقة الإنتاج في [production/](production/README.md) بتقول إزاي الفيديو يتعمل من السكريبت: هوية مكة فون والشخصيات والمرجعيات الحقيقية للمحل واللوجو والألوان والخط، والبرومبتات الجاهزة، والصوت واللهجة، وملف الحلقة، ومثال محلول من سكريبت لستوري بورد.

اللي محتاج يتبعت لنموذج: السكريبت + الريبو كامل بصوره. اللي يرجع منه: خطة وستوري بورد ولقطات وبرومبتات وسكربت صوت وخطة مونتاج، وبعدين الفحص حسب القايمة. من غير ما يخترع عربي جوّا الكادر، ولا أرقام ولا أسعار، ولا رقم تليفون من الذاكرة، ولا كلام عن العملة أو الدولار أو رسوم إنستاباي، ولا «مجاني» إلا لو مجاني فعلًا.

[START_HERE.md](START_HERE.md) أول سطر، و[production/README.md](production/README.md) التفاصيل. `python3 production/verify.py` بيتأكد إن كل صورة مرجعية موجودة ومطابقة، وإن اللينكات سليمة، وإن ملف الحلقة المثال بيعدّي.

## المراحل الست والبوابات

الشغل ماشي في ست مراحل بالترتيب، وأي مرحلة ما تبدأش قبل ما بوابة اللي قبلها تعدي.

| # | المرحلة | البنود | البوابة |
|---|---|---|---|
| ١ | السكريبت | ٤٩ | اعتماد إسلام لستيلز الهوك والنهاية والغلاف (بند ٩) قبل أول ريندر |
| ٢ | التوليد والتصوير | ٧٢ | بوابة الكليب: بنود المرحلة الآلية بتتقاس على كل كليب قبل توليد اللي بعده |
| ٣ | الصوت | ١٨ | اللودنيس والقمة والتشويه وأول صوت آليًا، وطبقة الصوت كاملة (N82) باليد |
| ٤ | النص والجرافيك | ٤٠ | بنود النص والإيقاع على الريل المجمّع، والراف كت ما يتصدّرش قبل ما P0 تعدي |
| ٥ | التصدير | ٢٩ | بوابة التصدير: ١١ بند آلي على الملف النهائي |
| ٦ | النشر | ١١ | اعتماد إسلام للنسخة دي بالذات (٧٠) قبل أي جدولة |

المراحل بتشيل ٢١٩ بند، والباقي ١٣ صف مش بند فحص: ١٠ صفوف أماكن المرجعيات و٣ بنود في ملحق الملحمة.

**الدرجات:** P0 يمنع النشر، P1 يتصلح إن أمكن قبل التسليم، P2 ملاحظة تنتقل للفيديو اللي بعده.
**النتايج:** PASS، وFAIL، و«مش مفحوص» (SKIP) بسبب مكتوب وما بيتحسبش PASS، وFLAG لبند واحد بس (N3) بيفضل مراجعة بشرية. المصطلحات كلها في [GLOSSARY.md](GLOSSARY.md).

## إزاي تشغّل فحص

Python 3.8 أو أحدث، ومن غير أي مكتبة تتنزّل.

```bash
python3 tools/qc.py validate          # المخطط + القواعد: تكرار الأرقام، البوابات، الأعداد، هاش المحتوى
python3 tools/qc.py stats             # الأعداد والجيل وهاش المحتوى
python3 tools/qc.py run-sheet --stage 3        # ورقة شغل لمرحلة، بترتيب القايمة
python3 tools/qc.py run-sheet --gate clip      # الـ١٧ بند الآلي بتاعة الكليب
python3 tools/qc.py check-item --id N44        # بند واحد: النص، والتفصيل، والبوابة، والأداة
python3 tools/qc.py check-item --id N44 --result FAIL --note "…" --out results.jsonl
python3 tools/qc.py run-sheet --stage 5 --results results.jsonl --json
python3 tools/qc.py build             # إعادة توليد YAML والوثائق والمصطلحات والمثال
```

كل أمر فيه `--json` لبرنامج يقرا الخرج. ورقة الشغل بتبان كده:

```text
RUN SHEET · المرحلة ٣ من ٦ — الصوت
17 بند · 3 آلي · جيل 29

## الصوت (17)
[ ] 50         P1 · بالعين — النطق صحيح ومفيش صوت مكرر أو قديم
[ ] N3         FLAG · بالعين — الكلام المنطوق مطابق للسكريبت المعتمد كلمة بكلمة
[ ] N4         P0 · آلي — صفر كلمات ممنوعة
…

## البوابات الآلية في الاختيار ده
بوابة الكليب: 2 بند — N11, 37
بوابة التصدير: 1 بند — N4
```

ومع ملف نتايج، نفس الأمر بيطبع الحكم وآخر سطرين هما اللي بيقرروا التسليم:

```text
## النتيجة: FAIL=1 · PASS=26 · SKIP=2
P0 مفتوحة أو فاشلة: مفيش
```

مثال كامل في [examples/run-sheet-stage-5-export.example.md](examples/run-sheet-stage-5-export.example.md). ولأي وكيل ذكاء اصطناعي، الدليل الكامل في [AGENTS.md](AGENTS.md).

## شكل البيانات

`data/checklist.json` هو الملف الأساسي، و`data/checklist.yaml` مرآة له، والمخطط في `schema/checklist.schema.json`.

```json
{
  "schema_version": "1.1.0",
  "meta": {
    "generation": 29,
    "generated_at": "2026-12-13",
    "source_url": "https://files.instinct.com/ubjqwt45icd5",
    "source_access": "PRIVATE",
    "content_sha256": "e7e05b5e…",
    "sync": { "contract": "…", "command": "…", "check_command": "…" }
  },
  "checklist": { "item_count": 232, "priority_counts": { "P0": 109, "P1": 94, "P2": 18 }, "…": "…" },
  "stages":   [ { "n": 1, "name_ar": "السكريبت", "name_en": "Script", "gate_ar": "…", "closes_when_ar": "…" } ],
  "sections": [ { "id": "script", "stage": 1, "name_ar": "السكريبت", "item_count": 15 } ],
  "gates":    { "clip": { "items": [ { "position": 1, "id": "58", "tool": "ffprobe -show_streams" } ] } },
  "glossary": [ { "term_ar": "بوابة", "term_en": "gate", "…": "…" } ],
  "items":    [ { "seq": 1, "key": "N44", "id": "N44", "section": "script", "stage": 1,
                  "priority": "P0", "result_kind": "PASS/FAIL", "gate": null,
                  "automated": false, "text": "الخطاف مكتوب ومقفول قبل أي توليد", "detail": "…" } ]
}
```

| الحقل | معناه |
|---|---|
| `meta` | الجيل، وتاريخ التوليد، ولينك الصفحة، وهاش المحتوى: الانحراف عن الصفحة بيبان من هنا |
| `seq` | ترتيب البند في القايمة كلها، من ١ لـ٢٣٢ |
| `key` | معرّف ثابت جوّه الملف |
| `id` | رقم البند زي ما هو على الصفحة: `58` أو `N100`. `null` في صفوف المرجعيات |
| `section` / `stage` | القسم ورقم المرحلة ١–٦، أو `null` لصفوف المرجعيات والملحق |
| `priority` | `P0` أو `P1` أو `P2`، أو `null` في صفوف المرجعيات وفي بند FLAG |
| `result_kind` | `PASS/FAIL` أو `FLAG` |
| `gate` / `gate_position` | البوابة (`clip` أو `export`) وترتيب البند جوّاها |
| `automated` | `true` للـ٢٨ بند اللي بيتحسبوا على الملف |
| `text` / `detail` | نص البند وتفصيله، حرفيًا من الصفحة. الصياغة الوحيدة |
| `fix_ar` / `check_ar` | إزاي البند يتصلح لما يفشل، وإزاي تتأكد إن الإصلاح نجح. موجودين في ١٩٦ بند (كل اللي مالهاش إصلاح مكتوب في التفصيل)، وعلى الصفحة كحقلين وفي آخر `detail` كمان عشان يظهروا في الصف — و`sync.py` بيفصلهم من `detail` عند المزامنة |
| `gates.*.items[].tool` | الأداة اللي بتقيس البند الآلي. الحد نفسه في `detail` |

`content_sha256` بيتحسب على نص البند وتفصيله وسطور `fix_ar` و`check_ar`، فأي تعديل في أي واحد فيهم بيغيّر الهاش، وبالتالي محتاج مدخل في `data/changelog.jsonl`.

## المزامنة مع الصفحة

الصفحة الحية هي المصدر، والريبو بيتبعها. `tools/sync.py` بيقرا تصدير الصفحة، ويعيد بناء `data/checklist.json` بترتيب الصفحة وأرقامها، وبيحافظ على الأجزاء المكتوبة (ملاحظات المراحل، وأدوات البوابات، والمصطلحات، والثوابت)، وبعدها بيعيد بناء الوثائق كلها.

```bash
python3 tools/sync.py --check --from page-export.json   # 0 متزامن · 2 الريبو ورا الصفحة
python3 tools/sync.py --from page-export.json           # مزامنة كاملة + إعادة بناء
```

المزامنة بتحتاج تصدير الصفحة من صاحبها.

## إزاي تحدّث القايمة

1. التعديل بيحصل على الصفحة الحية الأول: <https://files.instinct.com/ubjqwt45icd5>.
2. البند الجديد بياخد رقم `N` جديد، والرقم القديم ما بيتعادش استخدامه أبداً.
3. `python3 tools/sync.py --from page-export.json` بيجيب التعديل ويعيد بناء كل حاجة.
4. `python3 tools/qc.py validate` و`python3 tools/qc.py build --check` و`python3 tools/changelog.py append --note "…"`.
5. رقم جديد في `VERSION` وسطر في `CHANGELOG.md` وتاج عليه.

قواعد إضافة البند: العيب اللي يتكرر ٣ مرات يتحول P0 يمنع النشر؛ اللي حصل مرة واحدة أو دليله ضعيف يتعلّم ⚠ ودرجته P2؛ والبند اللي بيتولد في الكتابة مكانه قسم السكريبت مش قسم التصدير. التفاصيل في [CONTRIBUTING.md](CONTRIBUTING.md).

## قواعد كتابة الكود

سكربتات `tools/` وأي أتمتة في الريبو بتتكتب بقواعد ponytail: أول حل كامل يشتغل بأقل كود جديد، من غير ما يتقلّم الفاليديشن ولا معالجة الأخطاء ولا الأمان. النص كامل بمصدره ورخصته في [CODE_STANDARDS.md](CODE_STANDARDS.md). القواعد دي للكود بس، مش لبنود القايمة.

## الرخصة

محتوى القايمة والوثائق والثوابت: © مكة فون، كل الحقوق محفوظة. سكربتات `tools/` تحت MIT. شوف [LICENSE](LICENSE).

---

## English summary

A generated, portable copy of the Makka Phone video checklist: 232 items across 17 sections and 6
gated stages (script → generation and filming → voice → text and graphics → export → publishing),
with 28 automated checks in a clip gate (17) and an export gate (11). The Arabic item text is the
only wording of an item; English appears only in packaging (field names, README, AGENTS.md,
GLOSSARY.md, CLI help).

- `data/checklist.json` is the data, `data/checklist.yaml` mirrors it, `schema/checklist.schema.json` is its shape.
- `docs/` holds one document per stage, in the checklist's own order and numbering, generated from the data.
- `AGENTS.md` is the complete operating manual for an AI agent or program; `llms.txt` points at it.
- `python3 tools/qc.py validate | run-sheet | check-item | build | stats`, every command with `--json`.
- `python3 tools/sync.py --check` reports whether the repo is behind the live page
  (<https://files.instinct.com/ubjqwt45icd5>), which is the source of truth.
