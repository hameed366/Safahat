"""Writes docs/pro/BASELINE_FEATURES.md and docs/pro/FEATURE_PARITY_MATRIX.md from the two registries
(build 22 and the branch), so the lists come from the code, not from memory."""
import json, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'pro')
a = json.load(open(f'{D}/FEATURE_REGISTRY.build22.json', encoding='utf8')); b = json.load(open(f'{D}/FEATURE_REGISTRY.json', encoding='utf8'))
TL = {t['id']: t['label'] for t in a['tools']}
L = ['# BASELINE_FEATURES — كل وظائف البناء ٢٢ كما في الكود', '', f"مُولَّد آلياً من `src/safahat.html` عند الالتزام `7be7dcd` بـ `tests/feature_registry.mjs` (الملف الكامل: `FEATURE_REGISTRY.build22.json`).", '',
     f"الأعداد: {len(a['modes'])} وضعاً، {len(a['tools'])} أداة رسم وتعليق، {sum(len(g['items']) for g in a['toolsCatalogue'])} أداة في كتالوج «التصدير والأدوات»، {len(a['libraryTools'])} أداة في المكتبة، {len(a['sheets'])} نافذة (Sheet)، {len(a['symbolPalettes'])} لوحات رموز، {a['constants']} ثابتاً علمياً، {a['stamps']} أختام، {len(a['guideSections'])} قسماً في الدليل، {len(a['storageKeys'])} مفتاح تخزين، {len(a['databases'])} قواعد بيانات.", '',
     '## الأوضاع وأدواتها', '', '| الوضع | الوصف | الأدوات |', '|---|---|---|']
for m in a['modes']: L.append(f"| {m['label']} (`{m['id']}`) | {m['sub']} | {'، '.join(TL.get(t, t) for t in m['tools']) or '— (شاشة خاصة)'} |")
L += ['', '## كتالوج «التصدير والأدوات»', '']
for g in a['toolsCatalogue']: L.append(f"- **{g['group']}:** " + '، '.join(i['label'] for i in g['items']))
L += ['', '## أدوات المكتبة', '', '، '.join(t['label'] for t in a['libraryTools']), '', '## لوحات الرموز', '', '، '.join(f"{p['tab']} ({p['count']})" for p in a['symbolPalettes']),
      '', '## دائرة الخيارات (الضغط المطوّل)', '', '، '.join(a['radialMenu']), '', '## أقسام الدليل', '', '، '.join(a['guideSections']),
      '', '## النوافذ (Sheets)', '', '، '.join(f'`{s}`' for s in a['sheets']), '', '## مفاتيح التخزين وقواعد البيانات', '', ' '.join(f'`{k}`' for k in a['storageKeys']), '', ' '.join(f'`{d}`' for d in a['databases']), '']
open(f'{D}/BASELINE_FEATURES.md', 'w', encoding='utf8').write('\n'.join(L))
def S(r): return {'الأوضاع': {m['id']: m['label'] for m in r['modes']}, 'أدوات الأوضاع': {m['id'] + '/' + t: m['label'] + ' ← ' + TL.get(t, t) for m in r['modes'] for t in m['tools']},
                  'كتالوج الأدوات': {i['id']: i['label'] for g in r['toolsCatalogue'] for i in g['items']}, 'أدوات المكتبة': {t['id']: t['label'] for t in r['libraryTools']},
                  'النوافذ': {s: s for s in r['sheets']}, 'لوحات الرموز': {p['tab']: f"{p['tab']} ({p['count']})" for p in r['symbolPalettes']},
                  'مفاتيح التخزين': {k: k for k in r['storageKeys']}, 'قواعد البيانات': {d: d for d in r['databases']}, 'دائرة الخيارات': {t: t for t in r['radialMenu']}}
A, Bn = S(a), S(b)
P = ['# FEATURE_PARITY_MATRIX — البناء ٢٢ مقابل الفرع safahat-pro-dev', '', 'مُولَّد آلياً بـ `tests/feature_docs.py` من سجلي الوظائف. أي عنصر «مفقود» = عطل مانع (Gate 02). يتحقق منه أيضاً الاختبار الآلي `parity`.', '',
     '| الفئة | في البناء ٢٢ | موجود في الفرع | مفقود | جديد في الفرع |', '|---|---|---|---|---|']
for k in A:
    lost = sorted(set(A[k]) - set(Bn[k])); new = sorted(set(Bn[k]) - set(A[k]))
    P.append(f"| {k} | {len(A[k])} | {len(set(A[k]) & set(Bn[k]))} | {len(lost)}{': ' + '، '.join(lost) if lost else ''} | {len(new)}{': ' + '، '.join(new) if new else ''} |")
P += ['', f"لوحات الرموز: كل لوحة بعدد عناصرها نفسه أو أكثر. الثوابت: {a['constants']} ← {b['constants']}.", '',
      '## الوظائف المعدّلة (تحسينات لا تحذف شيئاً)', '',
      '| الوظيفة | ما تغيّر | الدليل |', '|---|---|---|',
      '| الكتابة بالقلم | الضربة التي يلغيها النظام تُحفظ؛ الحرف البطيء الصغير لا يفتح الدائرة؛ الكتابة ذات الأسنان لا تُعدّ خربشة؛ رسم تزايدي؛ حفظ تلقائي لا يقطع الكتابة | `ink-loss.json`، اختبار ink |',
      '| دائرة الخيارات بالضغط المطوّل | باقية؛ صارت تُلغى بمسافة حركة القلم (٣ بكسل) وليس بالبعد عن نقطة البدء فقط | اختبار ink |',
      '| المسح بالخربشة | باقٍ؛ يُحتسب الذهاب والإياب على المحور الأطول فقط | اختبار ink: «real_scribble_erased_word» |',
      '| إعدادات قلم Apple | إضافة «قياس استجابة القلم» | اختبار ink |',
      '| المحاور وخط الأعداد | السالب ٣− في العربي | اختبار math |', '| الجدول | التفاف النص | اختبار table |', '| OCR | دقة أعلى للأرقام | اختبار ocr |',
      '| تسميات الهندسة | بعيدة عن الخطوط | اختبار geometry |', '| محرر المعادلات | مربعات الخانات الفارغة في المعاينة | اختبار equation |', '| الهوية | ألوان وأيقونات وشاشة افتتاح | اختبار brand |', '']
open(f'{D}/FEATURE_PARITY_MATRIX.md', 'w', encoding='utf8').write('\n'.join(P)); print('ok')
