# QUICKSTART — من نص فاضي لورقة شغل

Python 3.8 أو أحدث، ومن غير أي مكتبة تتنزّل. مفيش `pip install`، ومفيش بيئة تتعمل.

## ١. نزّل الريبو

Linux / macOS:

```bash
git clone https://github.com/islamai-coder/makka-video-qc.git
cd makka-video-qc
python3 --version        # 3.8 أو أحدث
```

Windows (PowerShell):

```powershell
git clone https://github.com/islamai-coder/makka-video-qc.git
cd makka-video-qc
py --version
```

على ويندوز استخدم `py` مكان `python3` في كل الأوامر اللي تحت، أو `python` لو `py` مش موجود.

## ٢. اتأكد إن البيانات سليمة

```bash
python3 tools/qc.py validate
# ok: 229 items, 17 sections, 6 stages, 28 automated, generation 29
```

لو ظهر أي `ERROR`، البيانات مش سليمة، وما تشتغلش عليها لحد ما تتصحح.

## ٣. اطبع ورقة شغل لمرحلة

```bash
python3 tools/qc.py run-sheet --stage 3
```

```text
RUN SHEET · المرحلة ٣ من ٦ — الصوت
17 بند · 3 آلي · جيل 29

## الصوت (17)
البنود بتتفحص على ستيم الفويس قبل ما السبتايتل يتوقّت، عشان أي تصليح يحصل مرة واحدة.
[ ] 50         P1 · بالعين — النطق صحيح ومفيش صوت مكرر أو قديم
[ ] N3         FLAG · بالعين — الكلام المنطوق مطابق للسكريبت المعتمد كلمة بكلمة
[ ] N4         P0 · آلي — صفر كلمات ممنوعة
…
```

- `[ ]` بند لسه ما اتفحصش.
- `P0/P1/P2` درجة البند، و`آلي` معناه بيتقاس بأداة، و`بالعين` معناه مراجعة بشرية.

## ٤. سجّل النتيجة بند بند

```bash
python3 tools/qc.py check-item --id N10
python3 tools/qc.py check-item --id N10 --result FAIL --note "silencedetect: صمت 0.9 ث عند 00:00:18" --out results.jsonl
python3 tools/qc.py check-item --id N78 --result SKIP --note "نسخة الـfeed لسه ما اتعملتش" --out results.jsonl
```

`SKIP` أو `NOT-CHECKED` لازم معاهم `--note` بسبب. البند اللي ما اتفحصش ما بيتحسبش PASS.

## ٥. اطبع الورقة مليانة بالنتايج

```bash
python3 tools/qc.py run-sheet --stage 5 --results results.jsonl
```

آخر سطرين هما اللي بيقرروا التسليم:

```text
## النتيجة: FAIL=1 · PASS=26 · SKIP=2
P0 مفتوحة أو فاشلة: مفيش
```

لو فيه P0 في السطر الأخير، الفيديو ما يتسلّمش. مثال كامل شغال في
`examples/run-sheet-stage-5-export.example.md` (مثال توضيحي، مش تقرير فيديو حقيقي).

## ٦. لأي برنامج تاني يقرا النتايج

```bash
python3 tools/qc.py run-sheet --stage 5 --results results.jsonl --json > stage5.json
python3 tools/qc.py stats --json
python3 tools/qc.py validate --json
python3 tools/qc.py check-item --id N44 --json
```

كل أمر فيه `--json` بيرجّع JSON على stdout، والكود بيرجع ٠ لو تمام و٢ لو فيه مشكلة في المدخلات.
`validate` بيرجع ١ لو البيانات مش سليمة.

## ٧. حدّث الريبو لما الصفحة تتغير

الصفحة الحية هي المصدر: <https://files.instinct.com/ubjqwt45icd5>. الريبو بيتبعها:

```bash
python3 tools/sync.py --check --from page-export.json   # 0 = متزامن، 2 = الريبو ورا الصفحة
python3 tools/sync.py --from page-export.json           # يزامن ويعيد بناء الوثائق
python3 tools/qc.py build --check                       # الملفات المتولدة مش قديمة
```

`page-export.json` هو تصدير الصفحة ببياناتها. الصفحة خاصة، فالتصدير بيجي من قارئ الملفات بتاع
المنصة، أو من `--api --file-id ubjqwt45icd5` مع `INSTINCT_FILES_TOKEN` في البيئة.

## ٨. إعادة بناء كل الملفات المتولدة

```bash
python3 tools/qc.py build
```

بيولّد `data/checklist.yaml` و`docs/*.md` و`GLOSSARY.md` و`examples/run-sheet-stage-5-export.example.md`
من `data/checklist.json`. أي تعديل بالإيد في الملفات دي بيتمسح في أول بناء.

## لو حصلت مشكلة

| اللي بيظهر | معناه | الحل |
|---|---|---|
| `no such stage: 7` | رقم مرحلة غلط | المراحل من ١ لـ٦ |
| `no item with id or key 'X'` | الرقم أو المفتاح مش في القايمة | `python3 tools/qc.py run-sheet --stage N` واقرا الأرقام |
| `a skipped item needs a reason in --note` | `SKIP` من غير سبب | اكتب السبب في `--note` |
| `ERROR $.items[i]…` | بيانات مش مطابقة للـschema | ما تعدلش الـJSON بالإيد؛ الصلح على الصفحة وبعدها sync |
| `generated files are stale` | الملفات المتولدة قديمة | `python3 tools/qc.py build` |
| `BEHIND: the page changed` | الصفحة اتغيرت والريبو لسه | `python3 tools/sync.py --from page-export.json` |
