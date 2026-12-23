# من السكريبت للنشر | Production pipeline

اشتغل بملف مشروع لكل نسخة من [القالب](episode.template.json). سجّل رقم النسخة ومصدر السكريبت، رقم جيل القايمة وبصمتها من `tools/qc.py stats --json`، مين اعتمد إيه، وروابط الأدلة المسموح تحطها في مجلد المشروع الخاص. اعمل `S01`, `S02` للمشاهد و`S01-A`, `S01-B` للقطات. كل لقطة لها توقيت دخول/خروج، هدف، متكلم، مرجع شخصية ومكان، حركة وكادر ونور، ونقطة مونتاج. الفيديو والنتايج بره الريبو العام.

Store one private episode record per version. Bind QC evidence to the exact media and checklist version, not a previous cut. Use integer milliseconds and half-open intervals `[start_ms, end_ms)`. The seven production steps below map to the six existing QC stages; storyboard is part of stage 1. Use `python3 tools/qc.py run-sheet --stage N` for the real acceptance rules rather than this table alone.

| الخطوة / Step | المخرج / Deliverable | بوابة القبول / Acceptance |
|---|---|---|
| ١. السكريبت / Script, QC 1 | `script.ar.md`, `claims.tsv` | افتح بسبب يخلي المشاهد يكمل. خدمة رئيسية واحدة، مشكلة ← محاولة ← حل بالخدمة ← CTA، حوار مصري طبيعي وكلام الراوي غير مكرر. لكل حقيقة تجارية: النص، المصدر الحالي، التاريخ، الشرط، والنسخ المنطوقة والمكتوبة. قارن جملة السعر كاملة مش وجود رقمين في الجدول. اتأكد من عدم تكرار الفكرة في سجل المحتوى. / Separate source script, proposed edits and approved version. Strip unsupported copy before visual production. |
| ٢. ستوري بورد / Storyboard, QC 1 | `storyboard.jpg` واحد بكل اللقطات والأرقام والحوار والتوقيت + `episode.json` + معاينات الهوك والنهاية والغلاف | اقرأ المشهد من غير صوت؛ الحدث والاتجاه بصريًا واضحين. ثبّت الهوية والملابس والطول واللافتة، وتأكد من مفيش نص مشوه. خد اعتماد إسلام للستيلز (٩) قبل أول ريندر/توليد مدفوع. / No generation or spending before the QC 1 gate and any required spend approval. |
| ٣. لقطات / Shots, QC 2 | ملفات `Sxx-A_v01.mp4` + `shot-prompts.md` + فريم أول/وسط/آخر + `clip-results.jsonl` لكل لقطة | اربط الأصول الفعلية لكل لقطة. زوايا بتكشف ردود الفعل من غير قفزة محور؛ استمرار اتجاه النظر والإضاءة والإكسسوار. مفيش كتابات مولدة أو عيوب إيد/وش تغيّر الحدث. اختبر بوابة الكليب المطلوبة قبل التوليد التالي. / One deliberate take per shot by default; re-generate only when a logged defect fails a gate and any extra cost is authorized. |
| ٤. صوت / Audio, QC 3 | `dialogue.wav`, `narration.wav`, `ambience.wav`, `sfx.wav`, `mix.wav` + `audio-cues.tsv` | كل شخصية لها صوتها، والراوي مستقل يفسّر في الفراغات، ومؤثرات حقيقية مرتبطة بالفعل من غير ما تغطي الكلام. اطلب حوار مشكول للشفايف في التوليد حتى لو الصوت النهائي هيتسجل بعدين. قارن الشفايف على الأصوات الظاهرة، واختبر الميكس مسموع لوحده. / Lock audio before caption timing; confirm the full layer (N82) and resolve N3 by human review. Keep rights evidence for each sound/music source. |
| ٥. مونتاج / Edit, QC 4 | `rough-cut.mp4`, `subtitles.ar.srt`, `text-overlays/`, `end-card.png`, `cover.jpg` + `edit-notes.md` | ابدأ بسبب بصري وأول صوت في الحدود المطلوبة، اقطع التكرار، وحافظ على احتواء الكادر. السبتايتل والكارت واللوجو طبقات حقيقية منفصلة عن التوليد؛ افحص ترتيب الأرقام والحروف في أول ٣ ثواني وفي النهاية. افحص الكارت صوت وصورة وعاين الريل على موبايل. / No open P0 before export; prioritize legibility and matching dialogue over decorative motion. |
| ٦. فحص وتصدير / QC & Export, QC 5 | `episode-vNN.mp4`, `cover.jpg`, `subtitles.ar.srt`, `master`, `qc-results.jsonl`, `qc-report.md`, `phone-preview.png` | افحص ملف MP4 النهائي، مش الماستر: مقاس مطابق للمصدر (٧٢٠×١٢٨٠ حد أدنى)، معدل إطارات ثابت مطابق للمصدر، H.264، `yuv420p`، AAC حسب بند ٥٨؛ قِس اللودنيس والقمة بعد الترميز حسب البند ٥٧؛ شغّل كل بنود بوابة التصدير وتحقق من الصوت والصورة والـUI. / Bundle measurements, human checks, evidence and same-version identifiers. No unresolved P0 or P1 per N135; always keep N/A distinct from not checked. |
| ٧. نشر / Publish, QC 6 | `caption.ar.md`, `publish-record.json` + البصمة ومفتاح الموضوع | افحص النسخة والموضوع ضد سجل الأصول (N149)، وراجع الحقوق والجمهور والمنصة والميعاد. ممنوع نشر أو جدولة قبل اعتماد إسلام **لنفس النسخة** (٧٠) وأي خطوة فيها خطر حظر ترجع له (٧٧). / Approval is for the exact final file and authorized destination. If you are only preparing content, stop at `READY_FOR_FINAL_REVIEW`. Verify the actual published or scheduled entry and record its URL if publishing is authorized. |

## نموذج البرومبت للّقطة | Generator prompt contract

```text
SHOT: [shot ID / duration / ratio, based on approved episode record]
REFERENCES: [attach primary face/wardrobe and approved frame, real shop photo if visible]
CONTINUITY: [matching entrance/exit pose, gaze, wardrobe, shop layout, prop hand]
PERFORMANCE: [one specific action, one emotion, speaker and pause]
ARABIC FOR LIPS ONLY: [approved voweled Egyptian line; do not print any part on screen]
CAMERA/LIGHT: [shot size, position, safe space for overlay, motion, source/color continuity]
SOUND GUIDE: [ambience and syncing cues; final voice and mix are separate]
NEGATIVES: [no generated text, recast, wardrobe changes, new logos, synthetic signs,
  duplicate limbs, subtitles, watermarks or made-up phone/price details]
EDIT LATER: [hook/subtitle/CTA positions in editorial layer only; not instructions to render text]
```

لو الأداة ما بتقبلش الصور، ما تستخدمش الوصف لوحده علشان تعيد بناء وش المارد أو المحل. اكتب برومبت وخطة فقط أو اختار أداة بتقبل مراجع. ما تغيّرش إعدادات النموذج أو الجودة اللي إسلام اعتمدها لمشروع بعينه من نفسك. / Log actual tool/model settings and source frames per shot; provider settings and credit costs are not assumed from another project.

## ملاحظات تنفيذ | Edit and review

- مونتاج: اعمل نسخة بروكسي منفصلة لو محتاج؛ احتفظ بالماستر، وراجع أول/آخر فريم للّقطات. ما تستخدمش الزووم على استيل بدل حركة فعلية إلا لو السكريبت المعتمد بيسمح. لأي ستايل مدمج قديم استخدم الخلفية المموهة من نفس اللقطة بدل شرائط حمراء مسطحة، واتبع الثوابت الحالية لو مواصفة الكيت الأقدم تختلف.
- الصوت: جهز كل تراك لوحده؛ اتبع طريقة التطبيع بمرورين في N97 وقِس النسخة النهائية حسب ٥٧. ما تدخلش على النشر لو النطق، الراوي، الشفايف أو تسلسل الحوار لسه غامض. الموسيقى اختيارية حسب الفيديو؛ راجع الترخيص والكريديت ولا تفترض إن ملفات المرجع متاحة لإعادة التوزيع.
- العناوين: راجع مكان شريط الهوك والسبتايتل والـCTA على واجهة الريلز، وخذ في الاعتبار يمين الريل وإعلان الريلز لو مطبق (٨١ وN80). لو قوالب الكارت القديمة دخلت المنطقة المغطاة، اعمل معاينة محسّنة وخد اعتماد بدل نسخها عمياني. اقرأ النص RTL بالحجم الكامل، صفر مربعات أو أرقام مقلوبة، واختبر إنه مطابق للصوت.
- افصل المسودة عن التسليم: احتفظ بنسخة السكريبت ومونتاج وصوت ونتايج لنفس الـvNN، ولو اتغير أي جزء من الفيديو بعد الاعتماد أعد الاختبار والاعتماد على الملف الجديد.

## تسجيل الفحص | Evidence, not guesses

```sh
python3 tools/qc.py run-sheet --gate clip
python3 tools/qc.py run-sheet --gate export
python3 tools/qc.py check-item --id N44
python3 tools/qc.py run-sheet --stage 5 --results /path/to/qc-results.jsonl --json
```

الـCLI بيطلع معايير ويسجل نتايج، مش بديل عن أدوات القياس أو العين. سجّل المخرجات الفعلية (أداة، فريم/توقيت، قيمة مرصودة، ملف، نسخة). لو مش قادر تقيس: `SKIP` مع سبب. لو بند مش منطبق، سجّل `N/A` وسبب في تقرير يدوي منفصل وما تمررش `N/A` كقيمة للـCLI. ما تحولش الاتنين لـ`PASS`. لو الـCLI بيعرض P0 مفتوح بسبب بند غير منطبق، ضم قائمة الـN/A الموثقة لصاحب الاعتماد؛ ما تتجاوزش قرار التسليم. `FLAG` في N3 يحتاج مراجعة بشرية. المخرجات ما تبقاش `PUBLISHED` لمجرد إن الخطة خلصت.
