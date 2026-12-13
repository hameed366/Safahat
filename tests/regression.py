"""Safahat regression suite (Playwright, Chromium, no network).
Run:  python3 tests/build_test_site.py && python3 tests/regression.py
Writes tests/results/regression.json and .md with PASS / FAIL / UNTESTED / BLOCKED for every check."""
import asyncio, json, os, sys, time, base64, traceback
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'tests', 'site'); OUTD = os.path.join(ROOT, 'tests', 'results'); os.makedirs(OUTD, exist_ok=True)
PORT = 8833; BASE = f'http://localhost:{PORT}/'
def port_free():
    # a test server left running from an earlier run would serve the wrong build: refuse to start instead
    import socket; s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try: s.bind(('127.0.0.1', PORT)); return True
    except OSError: raise SystemExit(f'port {PORT} is already in use: stop the old test server first')
    finally: s.close()
R = []
def rec(group, name, status, detail=''):
    R.append({'group': group, 'name': name, 'status': status, 'detail': str(detail)[:300]})
TESTS = []
def test(group, name):
    def deco(f): TESTS.append((group, name, f)); return f
    return deco

def make_pdf(path, pages=3, text=True):
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(path)
    for i in range(pages):
        c.setFont('Helvetica', 22); c.drawString(72, 760, f'Safahat QA page {i+1}')
        if text:
            c.setFont('Helvetica', 12)
            for k in range(20): c.drawString(72, 720 - k * 22, f'Line {k+1}: SECRET-{i}-{k} the quick brown fox.')
        c.showPage()
    c.save()

class Ctx:
    pass

async def open_app(b, w=1024, h=1366, qa=True):
    m = await b.new_page(viewport={'width': w, 'height': h})
    m.errs = []; m.outside = []
    m.on('pageerror', lambda e: m.errs.append(str(e)[:200]))
    async def guard(route):
        u = route.request.url
        if u.startswith(BASE) or u.startswith('data:') or u.startswith('blob:'): await route.continue_()
        else: m.outside.append(u); await route.abort()
    await m.route('**/*', guard)
    await m.goto(BASE + ('index-qa.html' if qa else 'index.html')); await m.wait_for_timeout(2500)
    return m

async def load_pdf(m, path):
    await m.set_input_files('#fileOpen', [path])
    await m.wait_for_function('window.__t.S.pages.length>0', timeout=60000); await m.wait_for_timeout(1200)

async def bb(m): return await m.locator('.ov').first.bounding_box()
async def drag(m, x0, y0, x1, y1, steps=6):
    await m.mouse.move(x0, y0); await m.mouse.down(); await m.mouse.move(x1, y1, steps=steps); await m.mouse.up(); await m.wait_for_timeout(250)
def ann(m, js='a=>true'): return m.evaluate(f"__t.S.pages[0].annots.filter({js}).length")

# ---------------------------------------------------------------- core
@test('core', 'app loads offline with no errors')
async def t_load(c):
    ok = await c.m.evaluate("typeof __t.S==='object'&&typeof __t.setTab==='function'")
    return ok, ''
@test('core', 'open a 3-page PDF')
async def t_open(c):
    await load_pdf(c.m, c.pdf3); n = await c.m.evaluate('__t.S.pages.length'); return n == 3, f'{n} pages'
@test('draw', 'pen stroke')
async def t_pen(c):
    m = c.m; await m.evaluate("__t.setTab('draw');__t.setTool('pen')"); B = await bb(m)
    await drag(m, B['x']+100, B['y']+120, B['x']+300, B['y']+160); return await ann(m, "a=>a.type==='pen'") == 1, ''
@test('draw', 'axes: flat drag does not freeze (build 21 fix)')
async def t_axes(c):
    m = c.m; await m.evaluate("__t.setTool('axes')"); B = await bb(m); x, y = B['x']+120, B['y']+300
    await m.mouse.move(x, y); await m.mouse.down()
    for i in range(1, 8): await asyncio.wait_for(m.mouse.move(x+i*25, y), timeout=4)
    await asyncio.wait_for(m.mouse.move(x+220, y+180), timeout=4); await asyncio.wait_for(m.mouse.up(), timeout=4)
    c.axes_at = (x, y); return await asyncio.wait_for(ann(m, "a=>a.type==='axes'"), timeout=4) == 1, ''
@test('draw', 'tap shape opens properties; grid on')
async def t_props(c):
    m = c.m; x, y = c.axes_at; await m.mouse.click(x+60, y+60); await m.wait_for_timeout(400)
    if not await m.evaluate("!!document.querySelector('[data-igr]')"): return False, 'no sheet'
    await m.click('[data-igr="1"]'); await m.click('#itOk')
    return await m.evaluate("__t.S.pages[0].annots.find(a=>a.type==='axes').grid===1"), ''
@test('math', 'Arabic negatives: minus on the right (٣−), Latin -3')
async def t_sign(c):
    r = await c.m.evaluate("[__t.signNum(-3,false,x=>String(x).replace(/[0-9]/g,d=>'٠١٢٣٤٥٦٧٨٩'[d])),__t.signNum(-3,true,String),__t.signNum(4,false,String),__t.nlNum('٣−'),__t.nlNum('-٢٫٥'),__t.nlNum('٢٫٥−'),__t.nlNum('abc')]")
    return r == ['٣−', '-3', '4', -3, -2.5, -2.5, None], json.dumps(r, ensure_ascii=False)
@test('draw', 'number line custom range 0..1 step ٠٫٢٥')
async def t_nl(c):
    m = c.m; await m.evaluate("__t.setTool('numline')"); await m.wait_for_timeout(200)
    await m.fill('#pnl0', '٠'); await m.fill('#pnl1', '١'); await m.fill('#pnls', '٠٫٢٥'); B = await bb(m)
    await drag(m, B['x']+100, B['y']+560, B['x']+600, B['y']+590)
    nl = await m.evaluate("(()=>{const a=__t.S.pages[0].annots.find(a=>a.type==='numline');return a&&[a.n0,a.n1,a.ns]})()")
    return nl == [0, 1, 0.25], str(nl)
@test('table', 'table cells + merge first row')
async def t_table(c):
    m = c.m; await m.evaluate("__t.setTab('annot');__t.S.props.shape.trows=3;__t.S.props.shape.tcols=3;__t.setTool('table')"); B = await bb(m)
    await m.mouse.click(B['x']+500, B['y']+800); await m.wait_for_timeout(600)
    n = await m.evaluate("document.querySelectorAll('#tbG textarea').length")
    if n != 9: return False, f'{n} cells'
    await m.fill('#tbG textarea[data-ij="1,0"]', 'أحمد'); await m.fill('#tbG textarea[data-ij="1,1"]', '٩٥')
    await m.click('#tbMulti'); await m.click('#tbG textarea[data-ij="0,0"]'); await m.click('#tbG textarea[data-ij="0,2"]'); await m.click('#tbMerge')
    await m.click('#tbOk'); await m.wait_for_timeout(300)
    t = await m.evaluate("(()=>{const a=__t.S.pages[0].annots.find(a=>a.type==='table');return a&&a.merge})()")
    return t == [[0, 0, 1, 3]], json.dumps(t)
@test('math', 'insert equation with the equation tool')
async def t_eq(c):
    m = c.m; await m.evaluate("__t.setTool('eq')"); B = await bb(m); await m.mouse.click(B['x']+700, B['y']+250); await m.wait_for_timeout(500)
    if not await m.evaluate("!!document.getElementById('cvT')"): return False, 'editor did not open'
    await m.fill('#cvT', 'س^٢ + ٣'); await m.wait_for_timeout(200); await m.click('#cvOk'); await m.wait_for_timeout(400)
    return await ann(m, "a=>a.type==='math'") == 1, ''
@test('guide', 'user guide: 22 sections, opens on table, search')
async def t_guide(c):
    m = c.m; await m.evaluate("__t.guideSheet('table')"); await m.wait_for_timeout(300)
    g = await m.evaluate("[document.querySelectorAll('.guide details').length,[...document.querySelectorAll('.guide details')].filter(d=>d.open).map(d=>d.dataset.g)]")
    await m.fill('#gdQ', 'دمج'); await m.wait_for_timeout(150)
    hits = await m.evaluate("[...document.querySelectorAll('.guide details')].filter(d=>d.style.display!=='none').map(d=>d.dataset.g)")
    await m.evaluate("__t.closeSheet()"); await m.wait_for_timeout(300)
    return g[0] == 22 and g[1] == ['table'] and 'table' in hits, f'{g} {hits}'
@test('core', 'undo')
async def t_undo(c):
    m = c.m; b = await ann(m); await m.evaluate("__t.undo()"); a = await ann(m); return a == b-1, f'{b}->{a}'
@test('export', 'save PDF with annotations and reopen')
async def t_save(c):
    r = await c.m.evaluate("(async()=>{const b=await __t.buildPdf({});const L=b.length;const d=await __t.pdfjs.getDocument({data:b}).promise;return [L,d.numPages]})()")
    return r[1] == 3 and r[0] > 1000, f'{r[0]} bytes {r[1]} pages'
@test('i18n', 'English interface')
async def t_en(c):
    m = c.m; await m.evaluate("__t.setAppLanguage('en')"); await m.wait_for_timeout(600)
    lab = await m.evaluate("document.getElementById('modeName').textContent")
    await m.evaluate("__t.setAppLanguage('ar')"); await m.wait_for_timeout(400)
    return bool(lab) and not any('؀' <= ch <= 'ۿ' for ch in lab), lab
@test('core', 'IndexedDB library available')
async def t_idb(c):
    return await c.m.evaluate("(async()=>{const r=await indexedDB.databases?.();return !r||r.some(d=>/safahat/.test(d.name))})()"), ''

async def main():
    import subprocess
    port_free(); srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    c = Ctx(); c.pdf3 = os.path.join(SITE, 'qa-3.pdf'); make_pdf(c.pdf3)
    c.pdf300 = os.path.join(SITE, 'qa-300.pdf')
    if not os.path.exists(c.pdf300): make_pdf(c.pdf300, 300)
    c.site = SITE; c.BASE = BASE; c.helpers = dict(open_app=open_app, load_pdf=load_pdf, bb=bb, drag=drag, ann=ann, rec=rec)
    sys.path.insert(0, os.path.dirname(__file__))
    try:
        import tests_extra; extra = tests_extra.TESTS
    except ImportError: extra = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); c.b = b
            c.m = await open_app(b)
            for g, n, f in TESTS + extra:
                try:
                    res = await asyncio.wait_for(f(c), timeout=180)
                    if isinstance(res, tuple) and len(res) == 3: rec(g, n, res[0], res[2])
                    else: rec(g, n, 'PASS' if res[0] else 'FAIL', res[1])
                except Exception as e:
                    rec(g, n, 'FAIL', 'exception: ' + repr(e)[:200])
            rec('core', 'no JavaScript errors on the main page', 'PASS' if not c.m.errs else 'FAIL', '; '.join(c.m.errs[:3]))
            rec('core', 'no outside requests (offline)', 'PASS' if not c.m.outside else 'FAIL', ', '.join(sorted(set(u.split('/')[2] for u in c.m.outside)))[:200])
            await b.close()
    finally:
        srv.terminate(); srv.wait()
    cnt = {s: sum(r['status'] == s for r in R) for s in ['PASS', 'FAIL', 'UNTESTED', 'BLOCKED']}
    json.dump({'when': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'counts': cnt, 'results': R}, open(os.path.join(OUTD, 'regression.json'), 'w'), ensure_ascii=False, indent=1)
    with open(os.path.join(OUTD, 'regression.md'), 'w', encoding='utf8') as f:
        f.write(f"# Regression results ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())})\n\n" + ' · '.join(f'{k}: {v}' for k, v in cnt.items()) + '\n\n| # | Group | Check | Status | Detail |\n|---|---|---|---|---|\n')
        for i, r in enumerate(R, 1): f.write(f"| {i} | {r['group']} | {r['name']} | {r['status']} | {r['detail'].replace('|','/')} |\n")
    for r in R: print(f"{r['status']:8} {r['group']:8} {r['name']}  {r['detail'][:120]}")
    print(cnt)
    sys.exit(1 if cnt['FAIL'] else 0)
if __name__ == '__main__': asyncio.run(main())
