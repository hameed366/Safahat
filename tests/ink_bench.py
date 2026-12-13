"""Ink (Apple Pencil path) measurements in Chromium — the web layer only.
Writes tests/results/ink-bench.json.  Usage: python3 tests/ink_bench.py [site-dir ...] [--cpu 4]
What it measures (same script for the baseline build and the current branch):
  - main-thread time spent in each pen move handler
  - pen-to-screen latency: from the pen event to the end of the next frame that paints it
  - frame intervals while writing (dropped frames)
  - long tasks (>50 ms) during a writing session that includes pauses (autosave runs in pauses)
  - strokes kept: normal strokes, a stroke ended by pointercancel, a slow small letter, quick dots
Synthetic PointerEvents run the app's real handlers, but this is not an iPad: WebKit and the Pencil
hardware are not here, so the numbers compare builds, they do not certify a device."""
import asyncio, json, os, sys, subprocess, time, statistics as stt
sys.path.insert(0, os.path.dirname(__file__)); import regression as R
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
CPU = int(sys.argv[sys.argv.index('--cpu')+1]) if '--cpu' in sys.argv else 1
DPR = float(sys.argv[sys.argv.index('--dpr')+1]) if '--dpr' in sys.argv else 1
args = [a for a in args if a != '--quick' and a not in (str(CPU), sys.argv[sys.argv.index('--dpr')+1] if '--dpr' in sys.argv else '')]
SITES = args or [os.path.join(ROOT, 'tests', 'site-base'), os.path.join(ROOT, 'tests', 'site')]

JS_SETUP = r"""async (n)=>{
  __t.setTab('draw'); __t.setTool('pen');
  const p=__t.S.pages[0];
  // n existing handwriting strokes on the page (60 points each), like a page of notes
  const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(7);
  for(let i=0;i<n;i++){const x0=.08+rnd()*.8,y0=.06+rnd()*.88,pts=[];for(let k=0;k<60;k++)pts.push([x0+k*.0012,y0+Math.sin(k/5)*.004]);p.annots.push({type:'pen',pts,color:'#1d4ed8',w:.003});}
  __t.drawOverlay(p.id); await new Promise(r=>setTimeout(r,300)); return p.annots.length;}"""

JS_INSTR = r"""()=>{
  const W=window;W.__ink={hand:[],lat:[],frames:[],lt:[],ids:[]};let t0=0,last=0,run=true;
  addEventListener('pointermove',e=>{if(e.pointerType==='pen'&&e.buttons)t0=performance.now();},true);
  addEventListener('pointerdown',e=>{if(e.pointerType==='pen')W.__ink.ids.push(e.pointerId);},true);
  addEventListener('pointermove',e=>{if(e.pointerType!=='pen'||!e.buttons)return;const t1=performance.now();W.__ink.hand.push(t1-t0);const ts=e.timeStamp;
    requestAnimationFrame(()=>{W.__ink.lat.push(performance.now()-ts);});},false);
  const loop=t=>{if(last)W.__ink.frames.push(t-last);last=t;if(W.__ink)requestAnimationFrame(loop)};requestAnimationFrame(loop);
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())W.__ink.lt.push(e.duration)}).observe({type:'longtask'});}catch(e){}
  return true;}"""
JS_STATS = r"""()=>{const I=window.__ink;const q=(a,f)=>{if(!a.length)return null;const s=[...a].sort((x,y)=>x-y);return +s[Math.min(s.length-1,Math.floor(f*s.length))].toFixed(2);};
  return {handler_ms:{p50:q(I.hand,.5),p95:q(I.hand,.95),max:q(I.hand,1),n:I.hand.length},latency_ms:{p50:q(I.lat,.5),p95:q(I.lat,.95),max:q(I.lat,1)},
    frames:{n:I.frames.length,p95:q(I.frames,.95),max:q(I.frames,1),over33:I.frames.filter(f=>f>33.4).length},longtasks:{n:I.lt.length,max:I.lt.length?+Math.max(...I.lt).toFixed(1):0,total:+I.lt.reduce((a,b)=>a+b,0).toFixed(1)}};}"""

async def pen(cdp, typ, x, y, pressure=.5):
    await cdp.send('Input.dispatchMouseEvent', {'type': typ, 'x': x, 'y': y, 'button': 'left', 'buttons': 0 if typ == 'mouseReleased' else 1,
                                                 'clickCount': 1, 'pointerType': 'pen', 'force': 0 if typ == 'mouseReleased' else pressure})
async def stroke(m, cdp, B, x, y, n, rate=240, small=False, slow=0, end='up'):
    import math
    px = lambda u, v: (B['x'] + u*B['width'], B['y'] + v*B['height'])
    await pen(cdp, 'mousePressed', *px(x, y))
    for k in range(1, n+1):
        u, v = (x + math.cos(k/n*6.28)*.004, y + math.sin(k/n*6.28)*.004) if small else (x + k*.0016, y + math.sin(k/4)*.006)
        await pen(cdp, 'mouseMoved', *px(u, v)); await asyncio.sleep(slow or 1/rate)
    if end == 'cancel':
        await m.evaluate("(()=>{const o=document.querySelector('.ov'),id=window.__ink.ids[window.__ink.ids.length-1];o.dispatchEvent(new PointerEvent('pointercancel',{pointerId:id,pointerType:'pen',bubbles:true}));})()")
    await pen(cdp, 'mouseReleased', *px(u, v))
async def count(m): return await m.evaluate('__t.S.pages[0].annots.length')

async def bench(site, n, pdf):
    R.port_free(); srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(R.PORT)], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            if DPR != 1:
                ctx = await b.new_context(viewport={'width': 1024, 'height': 1366}, device_scale_factor=DPR); m = await ctx.new_page(); m.errs = []; m.outside = []
                m.on('pageerror', lambda e: m.errs.append(str(e)[:200])); await m.goto(R.BASE + 'index-qa.html'); await m.wait_for_timeout(2500)
            else: m = await R.open_app(b)
            if CPU > 1:
                cdp = await m.context.new_cdp_session(m); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': CPU})
            await R.load_pdf(m, pdf)
            got = await m.evaluate(JS_SETUP, n)
            cdp = await m.context.new_cdp_session(m) if CPU == 1 else cdp
            await m.evaluate(JS_INSTR); B = await m.locator('.ov').first.bounding_box()
            n0 = await count(m)
            for s in range(24):   # a writing session; a 1.3 s pause after every 6th stroke lets autosave run
                await stroke(m, cdp, B, .1+(s % 6)*.13, .15+(s//6)*.06, 40)
                await asyncio.sleep(1.3 if s % 6 == 5 else .06)
            kept = await count(m) - n0
            res = await m.evaluate(JS_STATS)
            n0 = await count(m); await stroke(m, cdp, B, .1, .6, 30, end='cancel'); await asyncio.sleep(.2); kc = await count(m) - n0
            n0 = await count(m); await stroke(m, cdp, B, .5, .6, 40, small=True, slow=.02); await asyncio.sleep(.3); ks = await count(m) - n0
            radial = await m.evaluate("!!document.querySelector('.radial')")
            await m.evaluate("document.querySelectorAll('.radial').forEach(e=>e.remove())")
            n0 = await count(m)
            for i in range(10):
                await pen(cdp, 'mousePressed', B['x']+B['width']*(.2+i*.03), B['y']+B['height']*.72); await pen(cdp, 'mouseReleased', B['x']+B['width']*(.2+i*.03), B['y']+B['height']*.72); await asyncio.sleep(.05)
            kd = await count(m) - n0
            # a long continuous stroke (a drawing or a long underline): 400 pen moves
            await m.evaluate("(()=>{window.__ink.lat=[];window.__ink.frames=[];})()")
            await stroke(m, cdp, B, .05, .8, 400, rate=240)
            await asyncio.sleep(.3); lng = await m.evaluate(JS_STATS)
            res['long_stroke_400'] = {'latency_ms': lng['latency_ms'], 'frames': lng['frames']}
            # handwriting with teeth (like س ش) written right next to a dot: neither may be erased as a scribble
            n0 = await count(m)
            await pen(cdp, 'mousePressed', B['x']+B['width']*.62, B['y']+B['height']*.5); await pen(cdp, 'mouseReleased', B['x']+B['width']*.62, B['y']+B['height']*.5)
            import math
            px = lambda u, v: (B['x'] + u*B['width'], B['y'] + v*B['height'])
            await pen(cdp, 'mousePressed', *px(.55, .51))
            for k in range(1, 61):
                await pen(cdp, 'mouseMoved', *px(.55 + k*.0025, .51 - abs(math.sin(k/3))*.012)); await asyncio.sleep(1/240)
            await pen(cdp, 'mouseReleased', *px(.55 + 60*.0025, .51)); await asyncio.sleep(.3)
            teeth = f"{await count(m) - n0}/2"
            # small compact handwriting with many teeth (like a small «سس»), next to a dot written just before it
            n0 = await count(m)
            await pen(cdp, 'mousePressed', *px(.3, .44)); await pen(cdp, 'mouseReleased', *px(.3, .44))
            await pen(cdp, 'mousePressed', *px(.29, .45))
            for k in range(1, 49):
                await pen(cdp, 'mouseMoved', *px(.29 + k*.0007, .45 - abs(math.sin(k/2))*.012)); await asyncio.sleep(1/240)
            await pen(cdp, 'mouseReleased', *px(.29 + 48*.0007, .45)); await asyncio.sleep(.3)
            teeth2 = f"{await count(m) - n0}/2"
            res['strokes'] = {'written': 24, 'kept': kept, 'cancelled_kept': kc, 'slow_small_kept': ks, 'radial_opened_on_slow_letter': radial, 'dots_written': 10, 'dots_kept': kd, 'teeth_word_and_dot_kept': teeth, 'small_teeth_and_dot_kept': teeth2}
            res['existing_strokes'] = got; res['errors'] = m.errs[:3]
            await b.close(); return res
    finally: srv.terminate(); srv.wait()

async def main():
    pdf3 = os.path.join(R.SITE, 'qa-3.pdf'); R.make_pdf(pdf3)
    big = os.path.join(R.SITE, 'qa-300.pdf')
    if not os.path.exists(big): R.make_pdf(big, 300)
    out = {'when': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'engine': 'Chromium (Playwright), pen input through CDP Input.dispatchMouseEvent(pointerType=pen)', 'cpu_throttle': CPU, 'device_pixel_ratio': DPR, 'runs': []}
    for site in SITES:
        for n, pdf, nm in ([(600, pdf3, '600 strokes on the page')] if '--quick' in sys.argv else [(0, pdf3, 'empty page, 3-page PDF'), (600, pdf3, '600 strokes on the page'), (600, big, '600 strokes, 300-page PDF')]):
            for s in [site]:
                for d in ['qa-3.pdf', 'qa-300.pdf']:
                    src = os.path.join(R.SITE, d); dst = os.path.join(s, d)
                    if os.path.abspath(src) != os.path.abspath(dst) and os.path.exists(src): import shutil; shutil.copyfile(src, dst)
            r = await bench(site, n, pdf); r['site'] = os.path.basename(site); r['case'] = nm
            out['runs'].append(r); print(json.dumps(r, ensure_ascii=False))
    fn = os.path.join(R.OUTD, f'ink-bench{"-cpu"+str(CPU) if CPU>1 else ""}{"-dpr"+str(int(DPR)) if DPR!=1 else ""}.json')
    json.dump(out, open(fn, 'w'), ensure_ascii=False, indent=1); print('->', fn)
if __name__ == '__main__': asyncio.run(main())
