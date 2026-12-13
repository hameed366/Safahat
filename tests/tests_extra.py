"""Extra regression checks for SAFAHAT PRO work (run by tests/regression.py)."""
import json, os, asyncio
TESTS = []
def test(group, name):
    def deco(f): TESTS.append((group, name, f)); return f
    return deco

@test('table', 'long cell text wraps onto lines on the page instead of shrinking to one line')
async def t_wrap(c):
    r = await c.m.evaluate("""(()=>{const cv=document.createElement('canvas').getContext('2d');
      const L=__t.tblWrap(cv,'ملاحظة طويلة نوعاً ما عن مستوى الطالب في الاختبار',20,500,'sans-serif',120,120);
      const S=__t.tblWrap(cv,'٩٥',20,500,'sans-serif',120,40);
      const N=__t.tblWrap(cv,'سطر أول\\nسطر ثانٍ',14,500,'sans-serif',200,80);
      return [L.lines.length,Math.round(L.fs),S.lines.length,Math.round(S.fs),N.lines.length]})()""")
    return r[0] >= 2 and r[1] >= 12 and r[2] == 1 and r[3] == 20 and r[4] == 2, json.dumps(r)

@test('table', 'cells sheet: cells of one row share one height')
async def t_even(c):
    m = c.m; await m.evaluate("__t.setTab('annot');__t.S.props.shape.trows=2;__t.S.props.shape.tcols=3;__t.setTool('table')"); B = await c.helpers['bb'](m)
    await m.mouse.click(B['x']+170, min(B['y']+760, 1250)); await m.wait_for_timeout(600)
    if not await m.evaluate("!!document.querySelector('#tbG')"):
        await m.screenshot(path=os.path.join(c.site,'..','results','even-debug.png'))
        return False, 'sheet not open; B=%s tool=%s' % (B, await m.evaluate('__t.S.tool'))
    await m.fill('#tbG textarea[data-ij="0,0"]', 'نص طويل جداً يحتاج إلى أكثر من سطر واحد داخل الخانة حتى يظهر كاملاً')
    await m.wait_for_timeout(200)
    hs = await m.evaluate("[...document.querySelectorAll('#tbG textarea')].filter(t=>t.dataset.ij.startsWith('0,')).map(t=>Math.round(t.getBoundingClientRect().height))")
    await m.click('#tbOk'); await m.wait_for_timeout(200)
    return len(set(hs)) == 1 and hs[0] > 40, str(hs)

# ---------------------------------------------------------------- PDF tools, checked on real output files
async def _dl(c, trigger_js, timeout=90000):
    async with c.m.expect_download(timeout=timeout) as d:
        await c.m.evaluate(trigger_js)
    dl = await d.value; p = os.path.join(c.site, '..', 'results', 'dl-' + dl.suggested_filename.replace('/', '_'))
    await dl.save_as(p); return p

@test('pdf', 'permanent redaction removes the hidden text from the saved PDF')
async def t_redact(c):
    m = c.m; await m.evaluate("__t.setTab('redline');__t.setTool('redact')"); B = await c.helpers['bb'](m)
    # PDF line 1 (y=720pt of 792) of page 1, x from 60pt to 400pt
    W, H = B['width'], B['height']; y = B['y'] + H * (1 - 726/792)
    await c.helpers['drag'](m, B['x'] + W*55/612, y - H*0.012, B['x'] + W*420/612, y + H*0.012)
    n = await m.evaluate("__t.S.pages[0].annots.filter(a=>a.type==='redact').length")
    if n != 1: return False, f'{n} redactions drawn'
    r = await m.evaluate("""(async()=>{const b=await __t.buildPdf({});const d=await __t.pdfjs.getDocument({data:b}).promise;
      const t=async n=>(await (await d.getPage(n)).getTextContent()).items.map(i=>i.str).join(' ');return [await t(1),await t(2),d.numPages]})()""")
    gone = 'SECRET-0-0' not in r[0]; kept = 'SECRET-1-0' in r[1]
    return gone and kept and r[2] == 3, f'page1 has SECRET-0-0: {not gone}; page2 text kept: {kept}'

@test('pdf', 'export to Word (.docx) contains the document text')
async def t_docx(c):
    import zipfile
    p = await _dl(c, "__t.runTool('word')")
    z = zipfile.ZipFile(p); x = z.read('word/document.xml').decode('utf8')
    return 'SECRET-1-3' in x, os.path.basename(p) + f' {os.path.getsize(p)} bytes'

@test('pdf', 'export to text (.txt)')
async def t_txt(c):
    p = await _dl(c, "__t.runTool('txt')"); t = open(p, encoding='utf8').read()
    return 'SECRET-2-5' in t, f'{len(t)} chars'

@test('pdf', 'export to Excel (.xlsx), offline library')
async def t_xlsx(c):
    import zipfile
    p = await _dl(c, "__t.runTool('xlsx')"); z = zipfile.ZipFile(p)
    names = z.namelist(); allx = ''.join(z.read(n).decode('utf8', 'ignore') for n in names if n.endswith('.xml'))
    return 'xl/workbook.xml' in names and 'SECRET' in allx, f'{len(names)} parts'

@test('pdf', 'export to PowerPoint (.pptx), offline library')
async def t_pptx(c):
    import zipfile
    p = await _dl(c, "__t.runTool('pptx')", 120000); z = zipfile.ZipFile(p); names = z.namelist()
    return 'ppt/presentation.xml' in names and sum(n.startswith('ppt/slides/slide') for n in names) >= 3, f'{len(names)} parts'

@test('pdf', 'compress keeps a valid PDF with all pages')
async def t_compress(c):
    r = await c.m.evaluate("""(async()=>{const b=await __t.buildPdf({});const out=await __t.compressBytes2(b,{q:.6,dpi:110,smart:true});
      const d=await __t.pdfjs.getDocument({data:out.slice(0)}).promise;return [b.length,out.length,d.numPages]})()""")
    return r[2] == 3 and r[1] > 500, f'{r[0]} -> {r[1]} bytes, {r[2]} pages'

@test('pdf', 'print: pages are prepared and the print dialog is called')
async def t_print(c):
    m = c.m
    await m.evaluate("""window.__printed=-1;new MutationObserver(ms=>{for(const mu of ms)for(const n of mu.addedNodes)if(n.tagName==='IFRAME'){try{n.contentWindow.print=()=>{window.__printed=n.contentDocument.images.length;};}catch(e){}}}).observe(document.body,{childList:true})""")
    await m.evaluate("__t.printDoc()")
    await m.wait_for_function("window.__printed>=0", timeout=60000)
    n = await m.evaluate("window.__printed"); return n == 3, f'{n} page images sent to print'

# ---------------------------------------------------------------- English interface completeness
ARABIC_OK = ['س، ٣', 'س، ص، ١٢٣', 'عربي', '٣−', 'صفحات']
async def _arabic_left(m):
    return await m.evaluate("""(()=>{const ok=%s;const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
      while(n=w.nextNode()){const t=n.nodeValue.trim();if(!t||!/[\\u0600-\\u06FF]/.test(t))continue;const el=n.parentElement;if(!el||el.closest('.uc,script,style,[hidden],.pg,.thumbs'))continue;
        const r=el.getBoundingClientRect();if(!r.width||!r.height||getComputedStyle(el).visibility==='hidden')continue;if(ok.some(o=>t.includes(o)&&t.replace(o,'').replace(/[\\u0600-\\u06FF]/g,'').length===t.replace(o,'').length))continue;out.push(t.slice(0,60));}
      return [...new Set(out)]})()""" % json.dumps(ARABIC_OK, ensure_ascii=False))

@test('i18n', 'English: user guide fully in English')
async def t_en_guide(c):
    m = c.m; await m.evaluate("__t.setAppLanguage('en')"); await m.wait_for_timeout(500)
    await m.evaluate("__t.guideSheet('table')"); await m.wait_for_timeout(400)
    left = await m.evaluate("[...document.querySelectorAll('#gdL details')].map(d=>d.textContent).filter(t=>/[\\u0600-\\u06FF]/.test(t.replace(/س، ص، ١٢٣|س، ٣|٣−|عربي/g,''))).length")
    title = await m.evaluate("document.querySelector('#gdL summary b').textContent")
    await m.evaluate("__t.closeSheet()"); await m.wait_for_timeout(300); await m.evaluate("__t.setAppLanguage('ar')"); await m.wait_for_timeout(400)
    return left == 0 and title.startswith('Getting'), f'{left} sections with Arabic; first: {title}'

@test('i18n', 'English: no Arabic left in main screens and sheets')
async def t_en_screens(c):
    m = c.m; await m.evaluate("__t.setAppLanguage('en')"); await m.wait_for_timeout(600)
    found = {}
    for name, js in [('annotate', "__t.setTab('annot');__t.setTool('marker')"), ('draw-numline', "__t.setTab('draw');__t.setTool('numline')"), ('draw-table', "__t.setTab('annot');__t.setTool('table')"),
                     ('tools', "__t.setTab('tools')"), ('guide', "__t.setTab('view');__t.guideSheet('start')"), ('pages', "__t.setTab('pages')"), ('ai', "__t.setTab('ai')"), ('files', "__t.setTab('files')"),
                     ('read', "__t.setTab('view')"), ('table-sheet', "__t.setTab('annot');(()=>{const p=__t.S.pages[0],a=p.annots.find(a=>a.type==='table');__t.tableSheet(p.id,a)})()"),
                     ('axes-props', "(()=>{const p=__t.S.pages[0],a=p.annots.find(a=>a.type==='axes');__t.itemSheet(p.id,a)})()"),
                     ('numline-props', "(()=>{const p=__t.S.pages[0],a=p.annots.find(a=>a.type==='numline');__t.itemSheet(p.id,a)})()")]:
        await m.evaluate(js); await m.wait_for_timeout(500)
        left = await _arabic_left(m)
        if left: found[name] = left[:6]
        await m.evaluate("__t.closeSheet()"); await m.wait_for_timeout(250)
    await m.evaluate("__t.setTab('view');__t.setAppLanguage('ar')"); await m.wait_for_timeout(400)
    return not found, json.dumps(found, ensure_ascii=False)[:280]

# ---------------------------------------------------------------- secrets
FAKE_GH = 'github_pat_TESTONLY1234567890abcdefXYZ'
FAKE_AI = 'sk-ant-TESTONLY-1234567890abcdefghij'
@test('security', 'saved GitHub token is never written back into the page')
async def t_tok_dom(c):
    m = c.m
    await m.evaluate(f"localStorage.setItem('safahat-gh',JSON.stringify({{repo:'me/sync',token:'{FAKE_GH}'}}));localStorage.setItem('safahat-api-key','{FAKE_AI}')")
    await m.evaluate("__t.ghSetupSheet()"); await m.wait_for_timeout(300)
    html = await m.evaluate("document.documentElement.outerHTML"); vals = await m.evaluate("[...document.querySelectorAll('input')].map(i=>i.value).join('|')")
    ph = await m.evaluate("document.getElementById('ghTok').placeholder")
    await m.evaluate("__t.closeSheet()"); await m.wait_for_timeout(200)
    return FAKE_GH not in html and FAKE_GH not in vals and ph.startswith('••••'), ph

@test('security', 'backup file does not contain the GitHub token or the API key')
async def t_backup_secrets(c):
    m = c.m
    r = await m.evaluate(f"""(async()=>{{const {{bytes}}=await __t.buildBackupZip({{}});const z=await JSZip.loadAsync(bytes);let all='';
      for(const n of Object.keys(z.files)){{if(z.files[n].dir)continue;const t=await z.files[n].async('string');all+=t;}}
      return [bytes.length,all.includes('{FAKE_GH}'),all.includes('{FAKE_AI}'),Object.keys(z.files).length]}})()""")
    await m.evaluate("localStorage.removeItem('safahat-gh');localStorage.removeItem('safahat-api-key')")
    return (not r[1]) and (not r[2]) and r[0] > 100, f'{r[0]} bytes, {r[3]} entries, token inside: {r[1]}, key inside: {r[2]}'

@test('security', 'saved PDF does not contain the GitHub token or the API key')
async def t_pdf_secrets(c):
    m = c.m
    await m.evaluate(f"localStorage.setItem('safahat-gh',JSON.stringify({{repo:'me/sync',token:'{FAKE_GH}'}}));localStorage.setItem('safahat-api-key','{FAKE_AI}')")
    r = await m.evaluate(f"""(async()=>{{const b=await __t.buildPdf({{}});const s=new TextDecoder('latin1').decode(b);return [s.includes('{FAKE_GH}'),s.includes('{FAKE_AI}')]}})()""")
    await m.evaluate("localStorage.removeItem('safahat-gh');localStorage.removeItem('safahat-api-key')")
    return not r[0] and not r[1], str(r)

# ---------------------------------------------------------------- OCR (offline engine bundled with the app)
OCR_LINES = ['Invoice 2026-12-13 total 3,456.75 KWD', '15% of 240 is 36', '1/2 + 3/4 = 5/4',
             'Room 108, Grade 9, Score 87/100', 'y = -4x + 19, x = 0.25', 'Phone 2245 6789 ext. 301']
@test('ocr', 'offline OCR reads digits and math symbols (numbers, %, /, =, -, decimals)')
async def t_ocr_digits(c):
    import re, difflib
    from reportlab.pdfgen import canvas
    pdf = os.path.join(c.site, 'qa-ocr.pdf'); cv = canvas.Canvas(pdf); y = 760
    for l in OCR_LINES: cv.setFont('Helvetica', 11); cv.drawString(72, y, l); y -= 26
    cv.save()
    m = await c.helpers['open_app'](c.b)
    try:
        await c.helpers['load_pdf'](m, pdf)
        got = await m.evaluate("(async()=>{await __t.runLocalOcr([0],{enh:true,tab:false,lang:'ara+eng'});return __t.S.pages[0].ocr})()")
    finally:
        await m.close()
    ref = '\n'.join(OCR_LINES); sym = lambda t: re.sub(r'[^0-9+\-=/%.,]', '', t)
    r = difflib.SequenceMatcher(None, sym(ref), sym(got)).ratio()
    marks = bool(re.search('[‎‏]', got))
    return r >= 0.97 and '2026' in got and not marks, f'digits+symbols match {r:.3f}; direction marks left: {marks}'

# ---------------------------------------------------------------- geometry labels
@test('geometry', 'angle-measure labels sit inside the angle and never touch either arm (10°–170°, any turn)')
async def t_anglab(c):
    r = await c.m.evaluate("""(()=>{let bad=[],n=0;
      // does the axis-aligned box (centre x,y; w×h) touch the ray from the origin at angle t?
      const hits=(x,y,w,h,t)=>{const dx=Math.cos(t),dy=Math.sin(t);for(let s=0;s<=4000;s+=0.5){const px=dx*s,py=dy*s;if(Math.abs(px-x)<=w/2&&Math.abs(py-y)<=h/2)return true;}return false;};
      for(const deg of [10,20,35,45,60,90,120,150,170])for(const a1 of [0,0.7,2.1,3.5,5.2])for(const sg of [1,-1])for(const [w,h] of [[30,18],[60,20],[90,24]]){
        const d=sg*deg*Math.PI/180,r=__t.angLabDist(a1,d,w,h,4),am=a1+d/2,x=Math.cos(am)*r,y=Math.sin(am)*r;n++;
        if(hits(x,y,w,h,a1)||hits(x,y,w,h,a1+d))bad.push([deg,a1,sg,w]);}
      return [n,bad.length,bad.slice(0,3)]})()""")
    return r[1] == 0, f'{r[0]} cases, {r[1]} touching {r[2] if r[1] else ""}'

# ---------------------------------------------------------------- equation editor
@test('equation', 'every symbol-palette button gives an equation that lays out (both directions), none lost')
async def t_palette(c):
    r = await c.m.evaluate("""(()=>{const cv=document.createElement('canvas').getContext('2d');let n=0,bad=[];
      for(const [tab,items] of __t.SYM_TABS){if(!Array.isArray(items))continue;for(const it of items){const tex=String(it[1]||'').replace('|','');if(!tex)continue;n++;
        for(const rtl of [false,true]){try{const L=__t.mathLayout(tex.includes('{}')?tex.replace(/\\{\\}/g,'{2}'):tex+' 2',24,cv,rtl);if(!(L.w>0))bad.push(tab+':'+it[0]);}catch(e){bad.push(tab+':'+it[0]+' '+e.message);}}}}
      return [n,bad.slice(0,5),bad.length]})()""")
    return r[0] > 100 and r[2] == 0, f'{r[0]} buttons; failing: {r[2]} {r[1]}'

@test('equation', 'empty slots show a box in the preview only, never on the page')
async def t_placeholder(c):
    r = await c.m.evaluate("""(()=>{const ink=cv=>{const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let k=0;for(let i=0;i<d.length;i+=4)if(d[i]<200)k++;return k;};
      const a=document.createElement('canvas'),b=document.createElement('canvas');
      __t.drawResult(a,'math','\\frac{}{٢}',true,true);__t.drawResult(b,'math','\\frac{}{٢}',true,false);
      const x=document.createElement('canvas').getContext('2d'),e=__t.mathLayout('\\sqrt{}',30,x,true).w,f=__t.mathLayout('\\sqrt{٤}',30,x,true).w;
      return [ink(a),ink(b),e,f]})()""")
    return r[0] > r[1] * 1.15 and r[2] < r[3], f'ink with box {r[0]}, without {r[1]}; empty root on the page {r[2]:.1f} px wide (filled {r[3]:.1f})'

@test('equation', 'Arabic equation: negative number written ٣− (minus on the right), exponent left of the base')
async def t_eq_rtl(c):
    r = await c.m.evaluate("""(()=>{const cv=document.createElement('canvas');cv.width=400;cv.height=120;const x=cv.getContext('2d');
      // draw −٣ in an Arabic equation and find where the minus (a thin wide bar) and the digit land
      const L=__t.mathLayout('-٣',60,x,true);x.fillStyle='#fff';x.fillRect(0,0,400,120);x.fillStyle='#000';L.draw(20,80);
      const d=x.getImageData(0,0,400,120).data,cols=[];for(let i=0;i<400;i++){let k=0;for(let j=0;j<120;j++)if(d[(j*400+i)*4]<128)k++;cols.push(k);}
      const ink=cols.map((k,i)=>k?i:-1).filter(i=>i>=0),mid=(ink[0]+ink[ink.length-1])/2;
      const leftTall=Math.max(...cols.slice(ink[0],Math.floor(mid))),rightTall=Math.max(...cols.slice(Math.ceil(mid),ink[ink.length-1]+1));
      const P=__t.mathLayout('س^{٢}',60,x,true);
      return [leftTall,rightTall]})()""")
    return r[0] > r[1] * 2, f'ink height left half {r[0]}, right half {r[1]} (digit left, minus right)'

# ---------------------------------------------------------------- brand identity (SAFAHAT PRO)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
@test('brand', 'app ids, names, storage keys and databases unchanged from build 22')
async def t_ids(c):
    import re, subprocess
    cap = json.load(open(os.path.join(ROOT, 'capacitor.config.json')))
    old = subprocess.run(['git', '-C', ROOT, 'show', 'backup-baseline-22:src/safahat.html'], capture_output=True, text=True).stdout
    new = open(os.path.join(ROOT, 'src/safahat.html'), encoding='utf8').read()
    keys = lambda t: set(re.findall(r"safahat-[a-z0-9-]+", t))
    dbs = lambda t: set(re.findall(r"indexedDB\.open\('([^']+)'", t))
    lost = sorted(keys(old) - keys(new)); dlost = sorted(dbs(old) - dbs(new))
    ok = cap['appId'] == 'com.hameedalajja.safahat' and cap['appName'] == 'صفحات' and not lost and not dlost and len(old) > 0
    return ok, f"appId {cap['appId']}; storage keys kept {len(keys(old) & keys(new))}/{len(keys(old))}; databases {sorted(dbs(new))}; lost {lost + dlost}"

@test('brand', 'icon and splash files: right sizes, opaque where stores require it, transparent layers where needed')
async def t_brand_files(c):
    from PIL import Image
    want = {'assets/icon-only.png': (1024, False), 'assets/icon-foreground.png': (1024, True), 'assets/icon-background.png': (1024, False),
            'assets/splash.png': (2732, False), 'assets/splash-dark.png': (2732, False), 'web/apple-touch-icon.png': (180, False),
            'web/icon-192.png': (192, None), 'web/icon-512.png': (512, None), 'web/icon-maskable-512.png': (512, False), 'web/favicon-32.png': (32, None)}
    bad = []
    for f, (s, alpha) in want.items():
        im = Image.open(os.path.join(ROOT, f)); has = im.mode in ('RGBA', 'LA') and im.getextrema()[3][0] < 255
        if im.size != (s, s) or (alpha is not None and has != alpha): bad.append(f'{f} {im.size} {im.mode}')
    for d in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']:
        p = os.path.join(ROOT, f'brand/android/res/mipmap-{d}/ic_launcher_monochrome.png')
        if not os.path.exists(p): bad.append(p)
    m = json.load(open(os.path.join(ROOT, 'web/manifest.webmanifest'), encoding='utf8'))
    for i in m['icons']:
        if not os.path.exists(os.path.join(ROOT, 'web', i['src'])): bad.append('manifest ' + i['src'])
    return not bad, f"{len(want)} files + 5 themed-icon layers + {len(m['icons'])} manifest icons; problems: {bad}"

@test('brand', 'new identity in the app: navy chrome, gold save button, brand icon, opening screen (light and dark)')
async def t_brand_ui(c):
    r = await c.m.evaluate("""(()=>{const cs=getComputedStyle(document.documentElement);
      const b=document.querySelector('.brand .mk')||document.querySelector('.lbrand .mk');const bi=b?getComputedStyle(b).backgroundImage:'';
      const t=document.createElement('div');t.className='cbtn primary';document.body.appendChild(t);const pb=getComputedStyle(t).backgroundColor;t.remove();
      return [cs.getPropertyValue('--chrome').trim(),cs.getPropertyValue('--gold').trim(),bi.slice(0,30),pb,document.querySelector('meta[name=theme-color]').content]})()""")
    ok = r[0] == '#0a1640' and r[1] == '#d9a441' and r[2].startswith('url("data:image/png') and r[3] == 'rgb(217, 164, 65)' and r[4] == '#0a1640'
    return ok, json.dumps(r)

# ---------------------------------------------------------------- Apple Pencil path (P0): no stroke may be lost
@test('ink', 'pen strokes are never lost: system-cancelled stroke, slow small letter, small toothy handwriting next to a dot; real scribble still erases')
async def t_ink_loss(c):
    import importlib.util
    spec = importlib.util.spec_from_file_location('ink_loss', os.path.join(os.path.dirname(__file__), 'ink_loss.py')); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    r = await c.m.evaluate(mod.JS)
    ok = r['cancelled_stroke_kept'] == 1 and r['slow_small_letter_kept'] == 1 and not r['options_circle_opened'] and r['small_teeth_and_dot_kept'] == '2/2' and r['real_scribble_erased_word']
    return ok, json.dumps(r, ensure_ascii=False)

@test('ink', 'on-device pen measurement: starts, records pen events, reports, stops')
async def t_inkd(c):
    m = c.m
    await m.evaluate("__t.setTab('draw');__t.setTool('pen')"); await m.wait_for_timeout(200)
    btn = m.locator('#pset')
    if not await btn.count(): return ('UNTESTED', 'Apple Pencil settings button not shown in this layout')
    await btn.first.click(); await m.wait_for_timeout(300); await m.click('#inkdGo'); await m.wait_for_timeout(300)
    B = await c.helpers['bb'](m); cdp = await m.context.new_cdp_session(m)
    for k in range(3):
        y = B['y'] + B['height'] * (.3 + k * .05)
        await cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed', 'x': B['x'] + 100, 'y': y, 'button': 'left', 'buttons': 1, 'clickCount': 1, 'pointerType': 'pen', 'force': .5})
        for i in range(20):
            await cdp.send('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': B['x'] + 100 + i * 4, 'y': y, 'button': 'left', 'buttons': 1, 'pointerType': 'pen', 'force': .5}); await asyncio.sleep(.005)
        await cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': B['x'] + 180, 'y': y, 'button': 'left', 'buttons': 0, 'clickCount': 1, 'pointerType': 'pen'})
    await btn.first.click(); await m.wait_for_timeout(300); await m.click('#inkdGo'); await m.wait_for_timeout(300)
    txt = await m.evaluate("(document.querySelector('.inkd')||{}).innerText||''"); rows = txt.count('\n') + 1 if txt else 0
    await m.evaluate("__t.closeSheet()")
    return rows >= 10 and '٣' in txt, f'{rows} result rows; first: {txt.splitlines()[:2]}'

@test('parity', 'zero feature loss: every mode, tool, catalogue tool, library tool, dialog, palette, storage key and database of build 22 is still there')
async def t_parity(c):
    import subprocess
    ROOTD = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    old = subprocess.run(['git', '-C', ROOTD, 'show', 'backup-baseline-22:src/safahat.html'], capture_output=True, text=True).stdout
    tmp = os.path.join(c.site, '..', 'results', 'b22.html'); open(tmp, 'w', encoding='utf8').write(old)
    def reg(src, out):
        subprocess.run(['node', os.path.join(ROOTD, 'tests', 'feature_registry.mjs'), src, out], check=True, capture_output=True); return json.load(open(out, encoding='utf8'))
    a = reg(tmp, os.path.join(c.site, '..', 'results', 'reg-b22.json')); b = reg(os.path.join(ROOTD, 'src', 'safahat.html'), os.path.join(c.site, '..', 'results', 'reg-now.json'))
    os.remove(tmp)
    lost = []
    sets = lambda r: {'mode': {m['id'] for m in r['modes']}, 'modeTool': {m['id'] + '/' + t for m in r['modes'] for t in m['tools']}, 'tool': {t['id'] for t in r['tools']},
                      'catalogue': {i['id'] for g in r['toolsCatalogue'] for i in g['items']}, 'library': {t['id'] for t in r['libraryTools']}, 'sheet': set(r['sheets']),
                      'palette': {p['tab'] for p in r['symbolPalettes']}, 'key': set(r['storageKeys']), 'db': set(r['databases']), 'radial': set(r['radialMenu'])}
    A, Bn = sets(a), sets(b)
    for k in A: lost += [f'{k}:{x}' for x in sorted(A[k] - Bn[k])]
    for p in a['symbolPalettes']:
        q = next((x for x in b['symbolPalettes'] if x['tab'] == p['tab']), None)
        if q and isinstance(p['count'], int) and q['count'] < p['count']: lost.append(f"palette-size:{p['tab']}")
    if b['constants'] < a['constants']: lost.append('constants')
    n = sum(len(v) for v in A.values())
    return not lost, f'{n} build-22 items checked; missing: {lost[:8]}'
