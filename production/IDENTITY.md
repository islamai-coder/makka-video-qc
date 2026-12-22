# هوية مكة فون والشخصيات | Identity bible

## العالم والشكل | Look

فيديو تمثيل واقعي سينمائي في جهينة، سوهاج. الخدمة جزء من سبب المشكلة وحلها، مش إعلان ملزوق في الآخر. افتح بمشكلة أو مفارقة واضحة من أول ثانية، وخلي العلامة مقروءة في أول ٣ ثواني باللافتة الأصلية أو اللوجو. مشهد المحل يتبني من الصور الحقيقية: نفس مكان اللافتة، إطار الباب، الكاشير والرفوف. استخدم واجهة النهار للنهار واللافتة المضيئة لليل. خليك في نور طبيعي ولهجة مصرية مناسبة للمكان، من غير كاريكاتير أو 3D أو تقليد إعلان شركة تانية.

Photoreal live action in Juhayna, Sohag. The service resolves a real story beat. The hook is clear in the first second and the brand identifiable within three seconds. Match the real shop geometry and lighting; don't paste a different storefront or ask a generator to redraw its lettering.

## كاست متكرر | Recurring cast

| اختيار / Role | المرجع الأساسي / Primary reference | إيه اللي يثبت / Continuity lock |
|---|---|---|
| مارد مكة فون / Maared | [Turnaround](genie-maared-turnaround.jpg) · [مقارنة الزوايا فقط / secondary angles only](genie-maared-views.jpg) | نفس الوش، الحواجب والشنب الأحمرين، الشعر الأحمر بشكل شعلة، الجلد الطبيعي، جاكيت أحمر منقوش مع كاب، قميص وبنطلون وجزمة سوداء. ممنوع سلسلة دهب، حزام، عباية، جلابية، جلد أزرق أو وش ممثل تاني. الشيت الثانوي فيه جزمة حمرا وسلسلة: **مش مرجع لبس**. / The primary turnaround controls face, costume and silhouette. Do not copy the secondary sheet's chain, shirt pattern or red shoes. |
| مصطفى / Mostafa | [Mostafa](mostafa.jpg) | نفس الوش والشعر، تيشيرت كحلي، جينز، شنطة رمادي، جزمة بيضا. / Match the sheet, not a text-only lookalike. |
| أم أحمد / Om Ahmed | [Om Ahmed](om-ahmed.jpg) | نفس الوش ولفة الطرحة البيج، لبس ترابي هادي، والشنطة زي المرجع. / Keep scarf wrap, muted outfit and bag. |
| عم صلاح / Uncle Salah | [Uncle Salah](om-salah.jpg) | اسم الملف التاريخي `om-salah.jpg`، لكن الشيت لرجل كبير: طاقية بيضا، جاكيت بني، جلابية رمادي وكتيب. ما تبدّلش الدور بسبب اسم الملف. / Asset filename is historical; the visual is the older male character. |

المارد موظف المحل الافتراضي، إلا لو السكريبت المعتمد بيحدد استثناء بشري. ثبت طوله بالنسبة للناس والباب من أول ستيل معتمد لآخر لقطة؛ ما تخلطش بين نسخة قصيرة ونسخة بطول راجل عادي في فيلم واحد. لو السكريبت سايب الطول، اعرضه بطول إنسان عادي في الستايل بورد كاختيار إخراجي، مش كقرار ثابت لكل الحلقات. لو بيظهر بالسحر استخدم دخان أحمر خفيف حسب المشهد، من غير ما يغطي وشه. الأحمر القوي ليه وللبراند، مش لبس باقي الشخصيات. صوته مسرحي وواثق وخفيف الدم، مش مرعب؛ ثبّت بصمة كل شخصية عبر كل اللقطات.

Attach the actual image for each named character to every relevant shot and lock one approved still for framing, height, light, wardrobe and props. Crop an angle from the primary sheet if the generator copies panel labels; never pass the labels as scene text. Check first/middle/last frames and compare adjacent shots side by side. A materially different face, body scale, clothing or prop hand is a continuity failure. Record cosmetic drift; do not spend another credit on it unless it fails an actual gate.

## الثوابت البصرية | Brand graphics

- [اللوجو الشفاف الأصلي / transparent logo](makka-logo-cutout-transparent.png). مرة واحدة في كل لقطة: اللوجو كطبقة مونتاج، أو اللافتة الحقيقية لو واضحة وبتغطي نفس الوظيفة. لا كارت أبيض، لا إعادة رسم، لا لوجو مرتين. موضع ومقاس نوع الريل من [الثوابت](../docs/constants.md)، وراجع معاينة الموبايل مش الأرقام بس.
- الأحمر `#C80607`، الأحمر الغامق `#910302`، الأبيض `#FFFFFF`. الدهبي معدن في اللافتة والنقش والشريط حسب المرجع؛ ملوش كود مفترض. / Gold is a reference material, not an invented swatch.
- [Noto Kufi Arabic](NotoKufiArabic-Variable.ttf) للستايل المرجعي، مع [ترخيص الخط](OFL.txt). أي ستايل تاني يتقفل في معاينة نفس الفيديو؛ اختيارات شكل لفيلم سابق مش تغيير تلقائي للهوية. اكتب العربي كطبقة مونتاج باتجاه RTL وتشكيل الحروف، وجرّب Pillow + RAQM بنفس الخط لو محرك الحرق طلع مربعات. ملفات الصوت تتشكل للنطق؛ السبتايتل العامي من غير تشكيل، أبيض، سطر قصير، متزامن. افحص الأرقام بعد الريندر.
- هوك بار أحمر عليه جملة قصيرة. لو هوك الواجهة، النص على جزء فاضي تحت الواجهة من غير ما يغطي اللافتة أو يدخل تحت واجهة الريلز. عند الختام استخدم شريط «تابعنا ولايك وشير» بنمط المرجع، ميتزاحمش مع السبتايتل. ده CTA أساسي واحد، مش زر مقلد.
- [واجهة نهار](shop-day-reference.jpg) · [لافتة ليل](shop-night-sign-reference.jpg). الصور مقصوصة من فيديوهات المحل المرجعية للتركيز على المبنى واللافتة؛ ما تستعملهاش كتمثيل لعميل حقيقي ولا كمرجع لوشوش. الروابط لباقي زاوية المحل في [المراجع](../docs/references.md).

## كارت النهاية | End card

**ست خانات مرجعية في الكارت: ١ اللوجو، ٢ شريط «تابعنا ولايك وشير»، ٣ خانة الإيداع، ٤ خانة السحب، ٥ زر/رقم الاتصال، ٦ العنوان.** بص على [الكارت الأصلي](end-card-original-reference.png) كمرجع بصري، و[نسخة الشريط الذهبي](end-card-gold-cta-reference.png) كمرجع ترتيب فقط: الشريط فيها إعادة بناء، مش أصل الشريط. الاتنين صور مؤرشفة فيها نص تجاري، **مش طبقة جاهزة للنشر**. ما تستخرجش رقم أو سعر أو كلمة «مجاني» من البيكسل وتعتبره صالح دلوقتي. لو الدليل الحالي يسمح بالسطر، انسخه من سجل الحقائق المعتمد. لو السطر مش مثبت أو مش مناسب للخدمة، اعمل معاينة من غيره واعرضها للاعتماد بدل نشر الكارت القديم. لو بتغطي نص قديم استخدم رقعة معتمة ثابتة من أول فريم، مش Fade.

The six visual slots are logo, gold follow/like/share bar, deposit line, withdrawal line, business contact, main-branch address. Original art establishes the look; the rebuilt gold version is layout reference only. Preserve the approved visual identity, never copy stale claims. Read and speak the main location as «جهينة، سوهاج» with approved landmarks «بجوار فرع فودافون وصيدلية عابدين». The secondary branch belongs in the caption only if verified and required. Hold roughly 5 seconds and extend within the checklist guidance if needed for speech and legibility. Read the shop name, address and CTA aloud; verify on a real phone before delivery. Copy the approved contact from current evidence and the canonical `N2` rule, never from memory or an embedded image.

## النص والادعاءات | Hard negatives

- صفر عربي مولَّد داخل الكادر. ممنوع وصف حروف أو كتابة على واجهة أو شاشة أو كارت في برومبت اللقطة. اللافتة من المصدر الحقيقي، وكل نص مقصود في طبقة مونتاج منفصلة. لا واترمارك، لا واجهة تطبيق مزيفة أو بيانات عميل.
- ممنوع اختراع رقم أو سعر أو عمولة أو مدة خدمة أو ضمان أو تفوق، وممنوع ذكر عمولة إنستاباي أصلاً، حتى من غير رقم. «مجاني» مايتقالش إلا للإيداع، ولو متأكد إن الإيداع مجاني فعلاً في الحالة دي. منع كلام العملات والدولار وأسعار الصرف وتحويل العملات؛ مفيش إيحاء إن المحل بنك أو جهة مرخّصة. راجع المنطوق، النص المطبوع، الكابشن، الغلاف والكارت كلهم بنفس الدليل.
- Do not add fees, comparative speed/price claims, unconfirmed numbers, bank/regulated status, guarantees, currency/FX claims, or any mention of InstaPay fees. Use confirmed factual language, not disclaimers to excuse a bad claim. An omitted unsupported line isn't permission to invent replacement copy.
