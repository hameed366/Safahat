"""Deterministic pen-loss scenarios (synthetic PointerEvents through the app's own handlers; setPointerCapture is
stubbed because the browser only accepts it for pointers it created). Same script on build 22 and on the branch.
Usage: python3 tests/ink_loss.py [site ...]   -> tests/results/ink-loss.json"""
import asyncio, json, os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(__file__)); import regression as R
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = sys.argv[1:] or [os.path.join(ROOT, 'tests', 'site-base'), os.path.join(ROOT, 'tests', 'site')]
JS = r"""async()=>{Element.prototype.setPointerCapture=function(){};Element.prototype.releasePointerCapture=function(){};
  __t.setTab('draw');__t.setTool('pen');
  const o=document.querySelector('.ov'),b=o.getBoundingClientRect(),p=__t.S.pages[0];let id=500;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const ev=(t,x,y)=>o.dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'pen',isPrimary:true,bubbles:true,cancelable:true,clientX:b.left+x*b.width,clientY:b.top+y*b.height,pressure:t==='pointerup'?0:.5,buttons:t==='pointerup'||t==='pointercancel'?0:1}));
  const mv=(t,x,y)=>{ev(t,x,y);window.dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'pen',bubbles:true,clientX:b.left+x*b.width,clientY:b.top+y*b.height,buttons:1}));};
  const out={};let n0;
  // 1. stroke ended by pointercancel (system gesture) after 30 moves
  n0=p.annots.length;id++;ev('pointerdown',.1,.3);for(let k=1;k<=30;k++){mv('pointermove',.1+k*.004,.3+Math.sin(k/4)*.01);await sleep(4);}ev('pointercancel',.22,.3);await sleep(50);out.cancelled_stroke_kept=p.annots.length-n0;
  // 2. a slow small letter: 40 moves over 0.8 s inside a ~3 px circle
  n0=p.annots.length;id++;ev('pointerdown',.5,.3);for(let k=1;k<=40;k++){mv('pointermove',.5+Math.cos(k/40*6.28)*.004,.3+Math.sin(k/40*6.28)*.004);await sleep(20);}ev('pointerup',.5,.3);await sleep(80);
  out.slow_small_letter_kept=p.annots.length-n0;out.options_circle_opened=!!document.querySelector('.radial');document.querySelectorAll('.radial').forEach(e=>e.remove());
  // 3. small compact handwriting with teeth (like «سس») written just after a dot above it
  n0=p.annots.length;id++;ev('pointerdown',.3,.44);ev('pointermove',.3005,.44);ev('pointerup',.3005,.44);await sleep(30);
  id++;ev('pointerdown',.29,.45);for(let k=1;k<=48;k++){mv('pointermove',.29+k*.0007,.45-Math.abs(Math.sin(k/2))*.012);await sleep(4);}ev('pointerup',.2236,.45);await sleep(80);
  out.small_teeth_and_dot_kept=(p.annots.length-n0)+'/2';
  // 4. a real scribble over a word still erases it (the feature is kept)
  n0=p.annots.length;id++;ev('pointerdown',.6,.6);for(let k=1;k<=40;k++){mv('pointermove',.6+k*.002,.6);await sleep(4);}ev('pointerup',.68,.6);await sleep(30);
  id++;ev('pointerdown',.6,.6);for(let k=1;k<=60;k++){mv('pointermove',.6+(k%2?.08:0),.6+(k%3)*.002);await sleep(4);}ev('pointerup',.6,.6);await sleep(80);
  out.real_scribble_erased_word=(p.annots.length-n0)===0;
  return out;}"""
async def main():
    res = {}
    for site in SITES:
        pdf = os.path.join(site, 'qa-3.pdf'); R.make_pdf(pdf)
        R.port_free(); srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(R.PORT)], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
        try:
            async with async_playwright() as p:
                b = await p.chromium.launch(); m = await R.open_app(b); await R.load_pdf(m, pdf)
                r = await m.evaluate(JS); r['errors'] = m.errs[:3]; res[os.path.basename(site)] = r; print(os.path.basename(site), json.dumps(r, ensure_ascii=False))
                await b.close()
        finally: srv.terminate(); srv.wait()
    json.dump(res, open(os.path.join(R.OUTD, 'ink-loss.json'), 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': asyncio.run(main())
