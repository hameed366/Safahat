# BASELINE_FEATURES — كل وظائف البناء ٢٢ كما في الكود

مُولَّد آلياً من `src/safahat.html` عند الالتزام `7be7dcd` بـ `tests/feature_registry.mjs` (الملف الكامل: `FEATURE_REGISTRY.build22.json`).

الأعداد: 13 وضعاً، 40 أداة رسم وتعليق، 39 أداة في كتالوج «التصدير والأدوات»، 19 أداة في المكتبة، 47 نافذة (Sheet)، 10 لوحات رموز، 34 ثابتاً علمياً، 10 أختام، 22 قسماً في الدليل، 47 مفتاح تخزين، 3 قواعد بيانات.

## الأوضاع وأدواتها

| الوضع | الوصف | الأدوات |
|---|---|---|
| القراءة (`view`) | تكبير، وضع ليلي، بحث، قراءة بصوت | — (شاشة خاصة) |
| التعليق (`annot`) | تظليل، نص، كتابة يدوية، تحديد ذكي | تصفّح، تحريك، تحديد، تظليل، تظليل نص، تسطير، شطب، نص، معادلة، جدول، كتابة إلى نص، ملاحظة، ملاحظة صوتية، ختم، ممحاة |
| الرسم (`draw`) | قلم، أشكال، أسهم | تصفّح، تحريك، تحديد، قلم، كتابة إلى نص، مضلّع، مستطيل، دائرة، قطاع دائري، مثلث، قائم الزاوية، متوازي أضلاع، شبه منحرف، معيّن، خط، سهم، سهم مزدوج، محاور، خط الأعداد، جدول، معادلة، ممحاة |
| تحرير PDF (`edit`) | تعديل نصوص الملف وصوره وروابطه | تصفّح، تحريك، تحديد، تحرير النص، نص، صورة، رابط، تغطية، ممحاة |
| التعبئة والتوقيع (`sign`) | تعبئة النماذج، توقيع، ختم | تصفّح، تحريك، تحديد، نص، كتابة إلى نص، توقيع، ختم، ممحاة |
| الإدراج (`insert`) | صفحات، ملفات، صور، مسح ضوئي | تصفّح، تحريك، تحديد، صورة، رابط، ملاحظة، ملاحظة صوتية، ممحاة |
| المفضلة (`fav`) | أقلامك وأدواتك المحفوظة | تصفّح، تحريك، تحديد، قلم، كتابة إلى نص، تظليل، مستطيل، دائرة، مثلث، قائم الزاوية، خط، سهم، سهم مزدوج، ممحاة |
| القياس (`measure`) | أطوال، محيط، مساحة، زوايا | تصفّح، تحريك، تحديد، طول، محيط، مساحة، زاوية، ممحاة |
| الحجب (`redline`) | إخفاء المعلومات الحساسة | تصفّح، تحريك، تحديد، حجب، تغطية، ممحاة |
| الصفحات (`pages`) | ترتيب، تدوير، حذف، استخراج | — (شاشة خاصة) |
| التصدير والأدوات (`tools`) | تقسيم، ضغط، تحويل، علامة مائية | — (شاشة خاصة) |
| المساعد الذكي (`ai`) | محادثة، ترجمة، شرح، اختبارات | — (شاشة خاصة) |
| المجلد الخاص (`files`) | ملفات مشفّرة برمز سري ونسخ محفوظة | — (شاشة خاصة) |

## كتالوج «التصدير والأدوات»

- **تنظيم الملف:** دمج ملفات، تقسيم الملف، ترتيب الصفحات، إدراج صفحة فارغة، الفهرس والإشارات
- **التحرير والنماذج:** تحرير النص، تعبئة النماذج، إضافة روابط، ملاحظات لاصقة، التحديد الذكي، الكتابة اليدوية إلى نص ومعادلات
- **الماسح الضوئي:** مسح بالكاميرا، صور إلى PDF، البطاقة المدنية، فلاتر الصفحات، التعرّف الضوئي OCR
- **التحويل والضغط:** PDF إلى Word، PDF إلى Excel، PDF إلى PowerPoint، PDF إلى صور، PDF إلى نص، ضغط الحجم، ضغط الصور وتحويل صيغتها
- **الحماية والأمان:** حماية بكلمة مرور، المجلد الخاص، حجب المعلومات، علامة مائية، ترقيم الصفحات
- **التوقيع والمراجعة:** توقيع الملف، أختام التصحيح، قائمة التعليقات، البحث في النص، قراءة بصوت، عرض تقديمي
- **التحويل إلى PDF والمقارنة:** تحويل أي ملف إلى PDF، نص إلى PDF، جدول CSV إلى PDF، Word إلى PDF، مقارنة ملفين (Redline)

## أدوات المكتبة

مسح ضوئي، البطاقة المدنية، صور إلى PDF، دمج ملفات، تقسيم ملف، ضغط الحجم، ضغط الصور وتحويلها، PDF إلى Word، PDF إلى صور، فلاتر الصفحات، علامة مائية، ترقيم الصفحات، المساعد الذكي، التعرّف الضوئي OCR، عمليات على عدة ملفات، PDF إلى Excel، PDF إلى PowerPoint، حماية بكلمة مرور، المجلد الخاص

## لوحات الرموز

أساسي (28)، يوناني (33)، علاقات وأسهم (20)، مجموعات ومنطق (29)، دوال وتفاضل (37)، هندسة (26)، فيزياء (55)، كيمياء (55)، العناصر (118)، الثوابت (constants)

## دائرة الخيارات (الضغط المطوّل)

pen، marker، hwrite، text، shapes، lasso، eraser، undo، redo

## أقسام الدليل

البدء والمكتبة، الأوضاع وشريط الأدوات، القراءة، التعليق والتظليل، تحويل الكتابة اليدوية، المعادلات والرموز، الرسم والأشكال، تعديل شكل بعد رسمه، المحاور والشبكة، خط الأعداد، الجدول، التحديد والتحريك، قلم Apple والآيباد، تحرير PDF، التعبئة والتوقيع، القياس، تنظيم الصفحات، التعرّف الضوئي على النص، المساعد الذكي، الحفظ والمشاركة والتصدير، المجلد الخاص والمزامنة، اللغة والمظهر

## النوافذ (Sheets)

`axesSheet`، `backupSheet`، `batchSheet`، `bgSheet`، `clearAnnotsSheet`، `closeSheet`، `compressSheet`، `confirmSheet`، `contactSheet`، `docInfoSheet`، `exportFolderSheet`، `folderSheet`، `ghSetupSheet`، `guideSheet`، `historySheet`، `imgSheet`، `imgToolSheet`، `inkTrainSheet`، `itemSheet`، `labelSheet`، `libHelpSheet`، `mergeSheet`، `moveSheet`، `numSheet`، `openFontSheet`، `openLinkSheet`، `openNoteSheet`، `openPencilSheet`، `openSheet`، `openSignSheet`، `openStampSheet`، `openTextSheet`، `pickFolderSheet`، `pinSheet`، `protectSheet`، `redlineSheet`، `sectorSheet`، `shareAppSheet`، `shareReadySheet`، `shareSheet`، `splitSheet`، `stepsSheet`، `tableSheet`، `textPdfSheet`، `toPdfSheet`، `voiceSheet`، `wmSheet`

## مفاتيح التخزين وقواعد البيانات

`safahat-autosteps` `safahat-bgtol` `safahat-calc` `safahat-crpv` `safahat-favs` `safahat-font` `safahat-font-recent` `safahat-fonts` `safahat-gh` `safahat-hwlang` `safahat-hwmode` `safahat-imgtool` `safahat-ink-user` `safahat-lang` `safahat-language` `safahat-language-style` `safahat-lastbackup` `safahat-lastbackup-n` `safahat-layout` `safahat-lib` `safahat-libfview` `safahat-library` `safahat-libsort` `safahat-libview` `safahat-lvauto2` `safahat-lvoff` `safahat-mathdir` `safahat-mode` `safahat-ocrlang` `safahat-ok` `safahat-pencil` `safahat-pencil-seen` `safahat-props` `safahat-seeded` `safahat-sigs` `safahat-steps` `safahat-steps-say` `safahat-steps-subj` `safahat-style` `safahat-symtab` `safahat-sync` `safahat-sync-auto` `safahat-sync-pulled` `safahat-sync-pushed` `safahat-tbfmt` `safahat-theme` `safahat-tip-tapedit`

`safahat-fonts@v1` `safahat-lib@v1` `safahat-library@v1`
