# معيار فيديوهات مكة فون من السكريبت للنشر

**Makka Phone video QC standard** — ٢٢٩ بند في ١٧ قسم و٦ مراحل، لكل بند درجة (P0/P1/P2) وبوابة.
الصفحة الحية هي المصدر: <https://files.instinct.com/ubjqwt45icd5> · النسخة **29** · ١٣ ديسمبر ٢٠٢٦.

| | |
|---|---|
| البنود | ٢٢٩ |
| الأقسام | ١٧ |
| المراحل | ٦ |
| الدرجات | P0 = ١٠٧ · P1 = ٩٣ · P2 = ١٨ · بند واحد FLAG |
| البوابات الآلية | ٢٨ بند (١٧ على الكليب + ١١ على التصدير) |
| الترخيص | محتوى مكة فون، كل الحقوق محفوظة — شوف [LICENSE](LICENSE) |

## إيه ده

دي مش قايمة بتتسلّم لحد يشتغل بيها. دي المعيار اللي بيتشغّل على كل فيديو مكة فون، من أول سطر في السكريبت لآخر خطوة في النشر، عشان الشغل يمشي على قاعدة واحدة كل مرة. القايمة اتولدت من أخطاء حصلت في شغل حقيقي، وكل عيب جديد بيتحول بند.

الريبو ده نسخة من الصفحة الحية بشكلين: ملف بيانات يقدر أي برنامج يقراه (`data/checklist.json` ومعاه مرآة YAML)، ووثيقة لكل مرحلة تتقري بالعين. الملفات دي كلها متولدة من نفس البيانات، فمفيش نسختين بيختلفوا.

**النتائج مش هنا.** الريبو بيحمل المعيار نفسه، مش نتيجة فيديو معين. تقرير كل فيديو بيتكتب وقت الفحص ويذكر المرحلة اللي وقف عندها والبنود اللي اتفحصت وأي بند «مش مفحوص» وسببه.

## اللي في الريبو

```
README.md                     الملف ده
CHANGELOG.md                  سجل النسخ: كل نسخة من القايمة، وأولها النسخة 29
CONTRIBUTING.md               إزاي البند يتضاف وإزاي القايمة تتحدث
LICENSE                       الترخيص
VERSION                       29.0.0
data/checklist.json           البيانات الكاملة: ٢٢٩ بند + المراحل + الأقسام + البوابات + الثوابت
data/checklist.yaml           نفس البيانات بصيغة YAML لأي أداة
docs/stage-1-script.md        المرحلة ١ — السكريبت (٤٩ بند)
docs/stage-2-generation-filming.md   المرحلة ٢ — التوليد والتصوير (٧٢ بند)
docs/stage-3-voice.md         المرحلة ٣ — الصوت (١٧ بند)
docs/stage-4-text-graphics.md المرحلة ٤ — النص والجرافيك (٣٩ بند)
docs/stage-5-export.md        المرحلة ٥ — التصدير (٢٩ بند)
docs/stage-6-publish.md       المرحلة ٦ — النشر (١٠ بنود)
docs/automated-gates.md       البوابات الآلية: ٢٨ بند بحدودهم
docs/references.md            أماكن المرجعيات: فين كل أصل
docs/constants.md             الثوابت اللي ما تتغيرش (اللوجو، السبتايتل، الكارت، المنطقة الآمنة)
docs/appendix.md              ملحق: بنود الملحمة التاريخية
tools/qc.py                   فحص الملف + ورقة شغل لأي مرحلة + توليد الوثائق
```

## المراحل الست والبوابات

الشغل ماشي في ست مراحل بالترتيب، وأي مرحلة ما تبدأش قبل ما بوابة اللي قبلها تعدي.

| # | المرحلة | البنود | البوابة |
|---|---|---|---|
| ١ | السكريبت | ٤٩ | اعتماد إسلام لستيلز الهوك والنهاية والغلاف قبل أول ريندر |
| ٢ | التوليد والتصوير | ٧٢ | بوابة الكليب: ١٧ بند آلي بتتقاس على كل كليب قبل توليد اللي بعده |
| ٣ | الصوت | ١٧ | اللودنيس والقمة والتشويه وأول صوت + ٤ بنود بتتعلّم باليد |
| ٤ | النص والجرافيك | ٣٩ | الراف كت بيتقفل قبل التصدير |
| ٥ | التصدير | ٢٩ | بوابة التصدير: ١١ بند آلي على الملف النهائي |
| ٦ | النشر | ١٠ | اعتماد إسلام للنسخة دي بالذات قبل أي جدولة |

المراحل بتشيل ٢١٦ بند، والباقي ١٣ صف مش بند فحص: ١٠ صفوف أماكن المرجعيات و٣ بنود في ملحق الملحمة.

**الدرجات:** P0 يمنع النشر، P1 يتصلح إن أمكن قبل التسليم، P2 ملاحظة تنتقل للفيديو اللي بعده. بند واحد بس (N3، مطابقة الكلام المنطوق للسكريبت) بيطلع FLAG مش FAIL، والقرار النهائي فيه بمراجعة بشرية.

**البوابات الآلية:** ٢٨ بند بيتحسبوا على الملف — المقاس، البت ريت، الألوان، اللودنيس، السودا والتجميد والصمت، الـSSIM، وأرقام السبتايتل. أي FAIL في P0 من أي بوابة بيوقف التسليم. التفاصيل في [docs/automated-gates.md](docs/automated-gates.md).

## إزاي تشغّل فحص

محتاج Python 3.8 أو أحدث، من غير أي مكتبة زيادة.

```bash
# ١. فحص ملف البيانات نفسه: تكرار أرقام، بند في قسم مش موجود، بوابة بتشاور على بند مش آلي
python3 tools/qc.py validate
# ok: 229 items, 17 sections, 6 stages, 28 automated

# ٢. ورقة شغل لمرحلة واحدة، بعلامات تتعلم عليها
python3 tools/qc.py run-sheet --stage 3

# ٣. بوابة آلية بس
python3 tools/qc.py run-sheet --gate clip

# ٤. لبرنامج تاني يقراها
python3 tools/qc.py run-sheet --stage 5 --json

# ٥. إحصاء سريع
python3 tools/qc.py stats
```

ورقة الشغل بتبان كده:

```
RUN SHEET · المرحلة ٣ من ٦ — الصوت
17 بند · 1 قسم · 3 آلي

## الصوت (17)
[ ] 50                           P1 · بالعين — النطق صحيح ومفيش صوت مكرر أو قديم
[ ] N3                           FLAG · بالعين — الكلام المنطوق مطابق للسكريبت المعتمد كلمة بكلمة
[ ] N4                           P0 · آلي — صفر كلمات ممنوعة
...

## البوابات الآلية في الاختيار ده
بوابة الكليب: 2 بند — N11, 37
بوابة التصدير: 1 بند — N4
```

سجّل لكل بند PASS أو FAIL أو «مش مفحوص» مع السبب. أي FAIL في P0 بيوقف التسليم.

## شكل البيانات

`data/checklist.json` هو الملف الأساسي، و`data/checklist.yaml` مرآة له بنفس المحتوى.

```json
{
  "schema_version": "1.0",
  "checklist": { "generation": 29, "item_count": 229, "...": "..." },
  "stages":   [ { "n": 1, "name_ar": "السكريبت", "slug": "script", "doc": "stage-1-script", "...": "..." } ],
  "sections": [ { "id": "script", "stage": 1, "name_ar": "السكريبت", "item_count": 15 } ],
  "gates":    { "clip": { "items": [ { "position": 1, "id": "58", "label": "..." } ] }, "export": { "...": "..." } },
  "constants": [ { "label": "اللوجو", "value": "..." } ],
  "kit": ["..."],
  "history": [ { "n": 1, "name": "...", "detail": "..." } ],
  "items":    [ { "seq": 1, "key": "N44", "id": "N44", "section": "script", "stage": 1,
                  "priority": "P0", "result_kind": "PASS/FAIL", "gate": null,
                  "gate_position": null, "automated": false,
                  "text": "الخطاف مكتوب ومقفول قبل أي توليد", "detail": "..." } ]
}
```

| الحقل | معناه |
|---|---|
| `seq` | ترتيب البند في القايمة كلها |
| `key` | معرّف ثابت جوّه الملف (نفس رقم البند لو ليه رقم) |
| `id` | رقم البند زي ما هو على الصفحة: `58` أو `N100`. `null` في صفوف المرجعيات |
| `section` | معرّف القسم، زي `edit-sound` |
| `stage` | رقم المرحلة ١–٦، أو `null` لصفوف المرجعيات والملحق |
| `priority` | `P0` أو `P1` أو `P2`. `null` في صفوف المرجعيات وفي بند FLAG |
| `result_kind` | `PASS/FAIL` أو `FLAG` |
| `gate` | `clip` أو `export` للبنود الآلية، وإلا `null` |
| `gate_position` | ترتيب البند جوّه بوابته |
| `automated` | `true` للـ٢٨ بند اللي بيتحسبوا على الملف |
| `text` | نص البند زي ما هو مكتوب على الصفحة، من غير تغيير |
| `detail` | تفصيل البند: طريقة القياس والحد والسبب |

**نص البند ما بيتعدلش هنا.** أي تحرير في الصياغة بيحصل على الصفحة الحية، وبعدها الملف بيتولّد من جديد. `tools/qc.py validate` بيفشل لو فيه بند نصه فاضي أو مكرر أو بوابة بتشاور على بند مش موجود.

## إزاي تحدّث القايمة

1. البند الجديد أو التعديل بيحصل على الصفحة الحية الأول: <https://files.instinct.com/ubjqwt45icd5>. دي المصدر الوحيد.
2. البند الجديد بياخد رقم `N` جديد، والرقم القديم ما بيتعادش استخدامه أبداً، فتقارير الفحص القديمة بتوصل لنفس البند.
3. بيانات `data/checklist.json` بتتولّد من جديد من الصفحة.
4. `python3 tools/qc.py build` بيولّد من البيانات: مرآة YAML ووثيقة كل مرحلة والبوابات والثوابت. بعدها `python3 tools/qc.py validate`.
5. تعديل في `data/` أو `docs/` بالإيد مش مقبول: الملفات دي متولدة، و`python3 tools/qc.py build --check` بيكشف أي فرق.
6. النسخة الجديدة بتاخد رقم في `VERSION` وسطر في `CHANGELOG.md` وتاج عليها.

قواعد إضافة البند: العيب اللي يتكرر ٣ مرات يتحول P0 يمنع النشر؛ اللي حصل مرة واحدة أو دليله ضعيف يتعلّم ⚠ ودرجته P2؛ والبند اللي بيتولد في الكتابة مكانه قسم السكريبت مش قسم التصدير. التفاصيل في [CONTRIBUTING.md](CONTRIBUTING.md).

## الرخصة

محتوى القايمة والوثائق والثوابت: © مكة فون، كل الحقوق محفوظة. سكربت `tools/qc.py` تحت MIT. شوف [LICENSE](LICENSE).

---

## English summary

A generated, machine-readable copy of the Makka Phone video QC checklist: 229 items across 17 sections and 6 gated stages (script → generation/filming → voice → text/graphics → export → publish). Every item carries a stable id, a stage, a section, a priority (P0 blocks publishing, P1 fix before delivery, P2 note), and whether it is automated; 28 items are measured automatically by a per-clip gate (17) and an export gate (11).

- `data/checklist.json` is the data; `data/checklist.yaml` mirrors it.
- `docs/` holds one readable document per stage, generated from the data — never hand-edited.
- `python3 tools/qc.py validate` checks the data; `python3 tools/qc.py run-sheet --stage 3` prints a checkable run sheet; `python3 tools/qc.py build` regenerates the YAML mirror and `docs/`.

The live page (<https://files.instinct.com/ubjqwt45icd5>) is the source of truth; this repository is generated from it. Item text is kept verbatim in Arabic.
