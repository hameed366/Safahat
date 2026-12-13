"""Writes the brand guide (one self-contained bilingual HTML page) into the kit: guidelines/SAFAHAT-PRO-Brand-Guide.html"""
import os, base64, io, json
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); K = os.path.join(R, 'brand', 'SAFAHAT-PRO-BRAND-KIT')
def img(rel, w, fmt='PNG'):
    im = Image.open(os.path.join(K, rel)); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    b = io.BytesIO(); (im.convert('RGB') if fmt == 'JPEG' else im).save(b, fmt, quality=88); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def svg(rel): return 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(K, rel), 'rb').read()).decode()
import shutil; shutil.copyfile(os.path.join(R, 'brand/src/boot-phone-preview.png'), os.path.join(K, 'previews/boot-phone.png'))
T = json.load(open(os.path.join(K, 'tokens/safahat-pro-tokens.json'), encoding='utf8'))
C = T['color']
sw = lambda n, h, note='': f'<div class="sw"><i style="background:{h}"></i><b>{n}</b><code>{h}</code><small>{note}</small></div>'
html = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SAFAHAT PRO — دليل الهوية</title>
<style>
:root{{--navy:{C['navy900']};--navy2:{C['navy950']};--gold:{C['gold500']};--gold3:{C['gold300']};--paper:{C['paper50']};--ink:{C['ink']};--muted:#555f80;--line:#e1e5ef}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.7 "IBM Plex Sans Arabic","Segoe UI",Tahoma,sans-serif}}
header{{background:radial-gradient(120% 90% at 50% 30%,#183c92,var(--navy) 50%,var(--navy2));color:var(--paper);padding:56px max(20px,env(safe-area-inset-left)) 48px;text-align:center}}
header img{{width:132px;height:132px;border-radius:30px;box-shadow:0 24px 60px -14px rgba(0,0,0,.6)}}
header h1{{font:700 34px/1.2 "Readex Pro",sans-serif;margin:18px 0 4px}}header p{{margin:0;color:var(--gold3);letter-spacing:.4em;font:500 12px "Readex Pro",sans-serif;direction:ltr}}
main{{max-width:1040px;margin:0 auto;padding:12px max(18px,env(safe-area-inset-left)) 60px}}
h2{{font:700 22px "Readex Pro",sans-serif;margin:44px 0 6px;color:var(--navy)}}h2 small{{font:500 13px sans-serif;color:var(--muted);margin-inline-start:8px;direction:ltr}}
p.lead{{color:var(--muted);margin:0 0 16px;max-width:70ch}}
.grid{{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}
.card{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px;min-width:0}}
.card img{{width:100%;height:auto;display:block;border-radius:10px}}.card b{{display:block;margin-top:8px;font-size:13px}}.card small{{color:var(--muted);font-size:12px}}
.wide{{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}}
.dark{{background:var(--navy2);border-color:#1d2747;color:#e7eaf5}}.dark small{{color:#97a1c0}}
.sw{{display:grid;grid-template-columns:44px 1fr;grid-template-rows:auto auto;column-gap:10px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px}}
.sw i{{grid-row:span 3;width:44px;height:44px;border-radius:10px;border:1px solid rgba(0,0,0,.08)}}.sw code{{font-size:12px;color:var(--muted);direction:ltr;text-align:end}}.sw small{{font-size:11.5px;color:var(--muted)}}
table{{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff;border-radius:14px;overflow:hidden}}td,th{{border-bottom:1px solid var(--line);padding:9px 12px;text-align:start;vertical-align:top}}th{{background:#f4f5f9}}
.btns{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}.b{{font:700 14px "IBM Plex Sans Arabic",sans-serif;border-radius:12px;padding:10px 18px;border:1px solid transparent;min-height:44px}}
.b1{{background:{C['royal600']};color:#fff}}.b2{{background:var(--gold);color:#241604}}.b3{{background:#fff;color:var(--navy);border-color:#c9cfdf}}.b4{{background:#e6edfb;color:#163f95}}
.scroll{{overflow-x:auto}}.type .ar{{font:700 30px "Readex Pro",sans-serif}}.type .en{{font:700 26px "Readex Pro",sans-serif;direction:ltr;letter-spacing:.02em}}
.dont{{border-color:#f3c2bd}}.dont b{{color:#b42318}}
@media (prefers-reduced-motion:no-preference){{.pulse{{animation:p 1.15s cubic-bezier(.65,0,.35,1) infinite}}@keyframes p{{from{{transform:translateX(-110%)}}to{{transform:translateX(290%)}}}}}}
.bar{{width:160px;height:3px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden;margin:10px auto}}.bar i{{display:block;width:38%;height:100%;background:linear-gradient(90deg,transparent,var(--gold3),transparent)}}
</style></head><body>
<header><img src="{img('icons/master/safahat-pro-icon-rounded-1024.png', 264)}" alt="أيقونة صفحات"><h1>صفحات</h1><p>SAFAHAT PRO</p><div class="bar"><i class="pulse"></i></div></header>
<main>
<h2>الأيقونة الرسمية <small>Official icon</small></h2>
<p class="lead">الأيقونة المعتمدة كما هي: شريط ذهبي على شكل S يلتف حول صفحات ورقية فوق حقل كحلي. لا يُعاد رسم الشكل ولا تُغيَّر ألوانه؛ كل المقاسات مأخوذة من الملف الأصلي.</p>
<div class="grid">
<div class="card"><img src="{img('icons/master/safahat-pro-icon-default-1024.png', 300, 'JPEG')}" alt=""><b>الأساسية · Default</b><small>iOS · Android · المتاجر</small></div>
<div class="card"><img src="{img('icons/master/safahat-pro-icon-light-1024.png', 300, 'JPEG')}" alt=""><b>الفاتحة · Light</b><small>خلفية ورقية</small></div>
<div class="card"><img src="{img('icons/master/safahat-pro-icon-dark-1024.png', 300, 'JPEG')}" alt=""><b>الداكنة · Dark</b><small>الوضع الليلي</small></div>
<div class="card dark"><img src="{img('icons/master/safahat-pro-icon-dark-transparent-1024.png', 300)}" alt=""><b>داكنة شفافة · iOS 18 dark</b><small>يرسم النظام الخلفية</small></div>
<div class="card"><img src="{img('icons/master/safahat-pro-icon-tinted-1024.png', 300, 'JPEG')}" alt=""><b>المصبوغة · Tinted</b><small>تدرج رمادي</small></div>
<div class="card"><img src="{img('icons/master/safahat-pro-mark-mono-navy.png', 300)}" alt=""><b>أحادية اللون · Monochrome</b><small>أندرويد ١٣ وما بعده</small></div>
</div>
<h2>الأقنعة والمقاسات الصغيرة <small>Masks &amp; small sizes</small></h2>
<p class="lead">من اليمين: قناع iOS، الملف المربع، دائرة أندرويد، شكل أندرويد المربع المستدير، الأيقونة أحادية اللون بلون النظام. ثم الوضوح من ١٦ إلى ١٨٠ بكسل على خلفية فاتحة وداكنة.</p>
<div class="card scroll"><img style="min-width:640px" src="{img('previews/icon-masks-ios-android-themed.png', 1200, 'JPEG')}" alt=""></div>
<div class="card scroll" style="margin-top:12px"><img style="min-width:700px" src="{img('previews/icon-small-sizes.png', 1400, 'JPEG')}" alt=""></div>
<h2>الشعارات <small>Logos</small></h2>
<div class="grid wide">
<div class="card"><img src="{svg('logos/safahat-pro-logo-en-on-light.svg')}" alt="SAFAHAT PRO"><b>الأفقي الإنجليزي</b><small>على الفاتح</small></div>
<div class="card dark"><img src="{svg('logos/safahat-pro-logo-en-on-dark.svg')}" alt="SAFAHAT PRO"><b>الأفقي الإنجليزي</b><small>على الداكن</small></div>
<div class="card"><img src="{svg('logos/safahat-pro-logo-ar-on-light.svg')}" alt="صفحات"><b>الشعار العربي</b><small>على الفاتح — الأيقونة يمين الاسم</small></div>
<div class="card dark"><img src="{svg('logos/safahat-pro-logo-ar-on-dark.svg')}" alt="صفحات"><b>الشعار العربي</b><small>على الداكن</small></div>
</div>
<p class="lead" style="margin-top:12px">مساحة الأمان حول الشعار = نصف ارتفاع الأيقونة. أصغر ارتفاع للشعار الأفقي ٢٤ بكسل على الشاشة و٨ مم في الطباعة. النصوص في ملفات SVG محوّلة إلى مسارات فلا تحتاج إلى خط.</p>
<div class="grid wide">
<div class="card dont"><b>لا تفعل</b><small>لا تُمِل الأيقونة، ولا تغيّر ألوان الشريط أو الورق، ولا تضع ظلالًا أو حدودًا إضافية، ولا تضع الشعار على صورة مزدحمة، ولا تكتب الاسم بخط آخر.</small></div>
</div>
<h2>الألوان <small>Colour</small></h2>
<p class="lead">مستخرجة من الأيقونة نفسها: الكحلي للحقل والواجهة، والذهبي للتمييز والإجراء الرئيسي، والورقي للخلفيات الدافئة. الأزرق الملكي لون التفاعل في الواجهة الفاتحة.</p>
<div class="grid">{''.join([sw('كحلي ٩٥٠', C['navy950'], 'الخلفية الداكنة'), sw('كحلي ٩٠٠', C['navy900'], 'شريط الواجهة'), sw('كحلي ٨٠٠', C['navy800']),
 sw('ملكي ٧٠٠', C['royal700'], 'تأكيد'), sw('ملكي ٦٠٠', C['royal600'], 'التفاعل — فاتح'), sw('ملكي ٣٠٠', C['royal300'], 'التفاعل — داكن'),
 sw('ذهبي ٧٠٠', C['gold700'], 'نص ذهبي على فاتح'), sw('ذهبي ٥٠٠', C['gold500'], 'زر الحفظ'), sw('ذهبي ٣٠٠', C['gold300'], 'ذهبي على داكن'),
 sw('ورقي ٥٠', C['paper50']), sw('ورقي ٢٠٠', C['paper200']), sw('حبر', C['ink'], 'النص')])}</div>
<h2>التباين <small>Contrast (WCAG)</small></h2>
<div class="scroll"><table><tr><th>الزوج</th><th>النسبة</th><th>النتيجة</th></tr>
<tr><td>النص على الخلفية الفاتحة</td><td dir="ltr">16.5 : 1</td><td>AA ✓</td></tr><tr><td>النص الثانوي على الأبيض</td><td>6.3 : 1</td><td>AA ✓</td></tr>
<tr><td>الأبيض على الأزرق الملكي (الأزرار)</td><td>7.3 : 1</td><td>AA ✓</td></tr><tr><td>نص الشريط على الكحلي</td><td>15.5 : 1</td><td>AA ✓</td></tr>
<tr><td>الحبر الداكن على الذهبي (زر الحفظ)</td><td>7.8 : 1</td><td>AA ✓</td></tr><tr><td>الأزرق الفاتح على سطح داكن</td><td>7.2 : 1</td><td>AA ✓</td></tr>
<tr><td>الذهبي ٣٠٠ على الكحلي (الشاشة الافتتاحية)</td><td>11.1 : 1</td><td>AA ✓</td></tr></table></div>
<h2>الخطوط <small>Type</small></h2>
<div class="card type"><div class="ar">صفحات — قارئ ومحرر PDF</div><div class="en">SAFAHAT PRO — PDF reader &amp; editor</div>
<small>العناوين والاسم: Readex Pro (عربي ولاتيني) · النص: IBM Plex Sans Arabic · الرياضيات: Amiri، أرقام هندية، الأس يسار الأساس. السلّم: 12 · 13 · 14 · 16 · 19 · 24 · 32 · 44</small></div>
<h2>الأزرار <small>Buttons</small></h2>
<div class="card btns"><span class="b b2">حفظ PDF</span><span class="b b1">فتح ملف</span><span class="b b4">تحديد</span><span class="b b3">إلغاء</span>
<small style="flex-basis:100%">الذهبي للإجراء الرئيسي الوحيد في الشاشة (الحفظ)، والأزرق للتفاعل، والناعم للخيارات المفعّلة، والمحدد للإلغاء. ارتفاع اللمس ٤٤ بكسل على الأقل.</small></div>
<h2>الحركة <small>Motion</small></h2>
<div class="scroll"><table><tr><th>الرمز</th><th>القيمة</th><th>الاستعمال</th></tr>
<tr><td><code dir="ltr">--dur-fast</code></td><td><code dir="ltr">120ms</code></td><td>الضغط والتبديل</td></tr><tr><td><code dir="ltr">--dur</code></td><td><code dir="ltr">200ms</code></td><td>القوائم والأوراق المنبثقة</td></tr><tr><td><code dir="ltr">--dur-slow</code></td><td><code dir="ltr">360ms</code></td><td>الشاشة الافتتاحية والانتقالات الكبيرة</td></tr>
<tr><td><code dir="ltr">--ease-out</code></td><td><code dir="ltr">cubic-bezier(.2,.8,.2,1)</code></td><td>الدخول</td></tr><tr><td><code dir="ltr">--ease-io</code></td><td><code dir="ltr">cubic-bezier(.65,0,.35,1)</code></td><td>شريط التقدم</td></tr>
<tr><td>تقليل الحركة</td><td>—</td><td>عند تفعيله في الجهاز: لا انزلاق ولا تكبير، شفافية فقط</td></tr></table></div>
<h2>الشاشة الافتتاحية <small>Launch</small></h2>
<div class="grid wide"><div class="card dark"><img src="{img('previews/boot-phone.png', 360, 'JPEG')}" alt=""><b>داخل التطبيق</b><small>CSS فقط بلا تنزيل · تظهر الأيقونة والاسم وشريط ذهبي رفيع</small></div>
<div class="card dark"><img src="{img('splash/splash-2732.png', 360, 'JPEG')}" alt=""><b>شاشة النظام</b><small>iOS وAndroid — الشعار في الوسط، آمنة لكل الأبعاد</small></div></div>
</main></body></html>'''
os.makedirs(os.path.join(K, 'guidelines'), exist_ok=True)
open(os.path.join(K, 'guidelines/SAFAHAT-PRO-Brand-Guide.html'), 'w', encoding='utf8').write(html)
print(round(len(html)/1024), 'KB')
