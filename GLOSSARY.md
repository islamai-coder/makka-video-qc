<!-- Generated from data/checklist.json by tools/qc.py build. Do not edit by hand. -->
<!-- Source of truth: https://files.instinct.com/ubjqwt45icd5 · generation 31 · 2026-12-13 -->


# GLOSSARY · المصطلحات

Every term the checklist uses, once, in Arabic and English. The Arabic is the checklist's own wording; the English is packaging so a reader or a tool that does not read Arabic can follow.

| المصطلح | Term | التعريف | Definition |
|---|---|---|---|
| مرحلة | stage | واحدة من ست مراحل بالترتيب: السكريبت، والتوليد والتصوير، والصوت، والنص والجرافيك، والتصدير، والنشر. مفيش مرحلة بتبدأ قبل ما بوابة اللي قبلها تعدي. | One of six ordered stages: script, generation and filming, voice, text and graphics, export, publishing. No stage starts before the previous stage gate passes. |
| بوابة | gate | شرط قفل المرحلة: بنود P0 لازم تطلع PASS أو تتسجل «مش مفحوص» بسببه، والبوابة الآلية بتتحسب على الملف نفسه. | The condition that closes a stage: its P0 items must come out PASS or be logged as not checked with a reason. The automated gate is measured on the file itself. |
| P0 | P0 (blocks publishing) | بند لو فشل الفيديو ما ينزلش. | An item that blocks publishing: if it fails, the video does not go out. |
| P1 | P1 (fix before delivery) | يتصلح إن أمكن قبل التسليم. | Fix it before delivery if possible. |
| P2 | P2 (note) | ملاحظة تنتقل للفيديو اللي بعده. | A note that carries over to the next video. |
| PASS | PASS | البند عدى: القياس أو المراجعة طلعت مطابقة للحد. | The item passed: the measurement or the review matched the limit. |
| FAIL | FAIL | البند فشل: القياس أو المراجعة طلعت بره الحد. FAIL في P0 بيوقف التسليم. | The item failed: the measurement or review fell outside the limit. A P0 FAIL stops delivery. |
| مش مفحوص | not checked (SKIP) | البند ما اتفحصش لسبب مكتوب: مرجع ناقص، ملف مش موجود، أو الوقت خلص. ما بيتحسبش PASS، وما بيعتبرش المرحلة ناجحة. بعض الأدوات بتسميه SKIP. | The item was not checked, for a written reason: a missing reference, a missing file, or no time left. It never counts as PASS and never makes the stage pass. Some tools call this SKIP. |
| FLAG | FLAG | علامة مراجعة بشرية بدل FAIL آلي. بند واحد بس بيطلعها: N3، مطابقة الكلام المنطوق للسكريبت. | A human-review marker instead of an automated FAIL. Exactly one item produces it: N3, spoken words against the approved script. |
| بند آلي | automated item | بند بيتحسب على الملف بأداة، وليه رقم، وداخل في بوابة. ٢٨ بند آلي في القايمة. | An item measured on the file by a tool, with a number, inside a gate. There are 28 automated items. |
| بوابة الكليب | clip gate | ١٧ بند آلي بتتقاس على الكليب المتولّد قبل توليد اللي بعده، عشان العيب يتمسك قبل ما الكريديت كله يتصرف. | Seventeen automated items measured on each generated clip before the next clip is generated, so a defect is caught before more credits are spent. |
| بوابة التصدير | export gate | ١١ بند آلي بتتقاس على الملف النهائي قبل النشر. | Eleven automated items measured on the final file before publishing. |
| ورقة شغل | run sheet | قايمة بنود مرحلة واحدة بالترتيب، بعلامة تتعلم عليها ونتيجة لكل بند. بتطلعها tools/qc.py run-sheet. | The items of one stage in order, with a box to tick and a result for each. Printed by tools/qc.py run-sheet. |
| الثوابت | constants | أرقام متقاسة من الريل المعتمد: مكان اللوجو وحجمه، والسبتايتل، وشريط الاتصال، وكارت النهاية، والمنطقة الآمنة. ما تتغيرش من فيديو لفيديو. | Numbers measured from the approved reel: logo position and size, subtitle, call bar, end card, safe zone. They do not change from one video to the next. |
| أماكن المرجعيات | reference locations | قسم بيقول فين كل أصل ومرجع: مراجع المحل، وشيت الهوية، وكيت الستايل، والجرد، والمرجعيات المكملة. | The section that says where every asset lives: shop references, identity sheet, style kit, inventory, supplementary references. |
| جيل | generation | رقم نسخة الصفحة الحية. الجيل الحالي مكتوب في meta.generation، ولما يتغير يبقى في تغيير محتاج مزامنة. | The revision number of the live page. The current one is meta.generation; when it changes, the repo is out of date and needs a sync. |
