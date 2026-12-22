# دليل إنتاج فيديوهات مكة فون | Makka Phone Video Production

المدخل: السكريبت + نسخة كاملة من الريبو فيها الصور، مش رابط من غير ملفات. المخرج: خطة قابلة للتنفيذ ثم فيديو وملفات تسليم لو الأدوات والاعتمادات موجودة. كمل كل الشغل الآمن من غير أسئلة غير لازمة؛ وقف بس عند أصل ناقص، حقيقة تجارية غير مؤكدة، اعتماد مطلوب أو أداة مش متاحة. ما تقولش إنك ولّدت أو فحصت أو نشرت حاجة ما حصلتش.

**Input:** a script and the full repository, including binaries. **Output:** a production plan, then a checked delivery package when tools and approvals exist. Do all unblocked work. If you cannot render, deliver a storyboard, exact prompts, cue sheet and edit plan as `PLAN_ONLY`. Do not imply production or checks ran.

## اقرأ بالترتيب | Read in order

1. [AGENTS.md](../AGENTS.md): سياسة التشغيل وبوابات القايمة.
2. [هوية مكة فون والشخصيات](IDENTITY.md) + [فهرس الأصول](assets.json). افتح الصور الفعلية قبل ما تكتب برومبت، مش مجرد أسماء الملفات.
3. [خطوات الإنتاج](WORKFLOW.md) ثم [قالب المشروع](episode.template.json) و[مثال من سكريبت لستوري بورد](EXAMPLE.md).
4. [البرومبتات الجاهزة](PROMPTS.md) + [دليل الصوت واللهجة](VOICE.md) + [سجل الأخطاء](LESSONS.md).
5. [القايمة الأصلية](../data/checklist.json) و[ثوابتها](../docs/constants.md) و[البوابات الآلية](../docs/automated-gates.md). اقرا ورقة المرحلة من `tools/qc.py` وقت تنفيذها.

The production layer tells you what to make and how to hand it off. `data/checklist.json` is still the only QC item source. Its item text, details, ordering, priorities and sync are not rewritten here. Where a production example or an older style file disagrees with the current QC snapshot, use the current QC and do not silently change brand choices.

## أول رد للنموذج | First response contract

رجّع `PLAN_ONLY` أو `READY_FOR_STILLS_REVIEW`، مع: هدف الفيديو والخدمة الواحدة، السكريبت زي ما وصلك، تعديل مقترح منفصل لو فيه مشكلة، أسماء الأصول اللي فتحتها، قائمة المشاهد واللقطات، وبلوك واحد فيه الحاجات اللي واقفة. لو ناقص دليل على رقم أو ادعاء، شيله من مسودة التنفيذ واعمله `HOLD_CLAIM` لحد ما يتأكد. ما تكملش إلى توليد مدفوع من أول رد.

Return the one service and story goal, source script and separate proposed fixes, the exact references opened, shot and storyboard plan, and one short blocker list. Missing product or pricing evidence means omit the claim from production and record it as `HOLD_CLAIM`. Do not run paid generation in this response.

```sh
# repository root, Python 3.8+, no install
python3 tools/qc.py validate
python3 production/verify.py
python3 tools/qc.py run-sheet --stage 1
```

`production/verify.py` checks that the packaged assets match the manifest and that the example/template references are internally coherent. It's not a video check and can't approve a stage. Keep episode scripts, footage, claim evidence, customer details and production approvals outside this public repo.
