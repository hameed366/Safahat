"""Data compatibility: a document made and saved by build 22 opens in the current branch with nothing lost.
One browser profile (same origin, same IndexedDB and localStorage) is used by both builds, in order:
  1. build 22 (tests/site-base): open a PDF, add pen (with pressure), marker, text, equation, table, axes, number line,
     a shape with letters, settings; wait for autosave; read back what it stored.
  2. current branch (tests/site): open the app on the same profile, read the library and the same document.
Writes tests/results/data-compat.json and prints PASS/FAIL."""
import asyncio, json, os, sys, subprocess, time, tempfile, shutil
sys.path.insert(0, os.path.dirname(__file__)); import regression as R
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_SITE, NEW_SITE = os.path.join(ROOT, 'tests', 'site-base'), os.path.join(ROOT, 'tests', 'site')

MAKE = r"""async()=>{const p=__t.S.pages[0],P=p.annots;
  P.push({type:'pen',pts:[[.1,.1],[.12,.11],[.15,.1]],pr:[.3,.6,.9],color:'#1d4ed8',w:.004});
  P.push({type:'marker',pts:[[.1,.2],[.4,.2]],color:'#ffe14d',w:.022,op:.4});
  P.push({type:'text',pts:[[.5,.3]],text:'نص تجريبي ٣−',size:.02,color:'#111111'});
  P.push({type:'math',tex:'\\frac{١}{٢}+س^{٢}',rtl:true,size:.03,color:'#111111',pts:[[.6,.4]]});
  P.push({type:'table',pts:[[.1,.5],[.5,.6]],rows:2,cols:2,cells:[['أحمد','٩٥'],['',''],],head:1,color:'#111111',w:.002});
  P.push({type:'axes',pts:[[.6,.6],[.9,.9]],nums:'ar',grid:1,color:'#111111',w:.002});
  P.push({type:'numline',pts:[[.1,.8],[.5,.8]],n0:0,n1:1,ns:.25,nums:'ar',color:'#111111',w:.002});
  P.push({type:'poly',pts:[[.2,.7],[.3,.7],[.25,.62]],closed:true,labels:['أ','ب','ج'],angs:[1,0,0],color:'#111111',w:.003});
  __t.drawOverlay(p.id);await __t.saveProject();await new Promise(r=>setTimeout(r,800));
  return JSON.parse(JSON.stringify(P));}"""
READ = r"""async()=>{const open=(n)=>new Promise((ok,no)=>{const r=indexedDB.open(n);r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);});
  const db=await open('safahat-library');const tx=db.transaction(db.objectStoreNames,'readonly');const all=s=>new Promise(ok=>{const r=tx.objectStore(s).getAll();r.onsuccess=()=>ok(r.result);});
  const docs=await all('docs'),data=await all('data');
  const d=data.find(x=>x.pages&&x.pages.some(p=>p.annots&&p.annots.length>=8));
  const keys=Object.keys(localStorage).filter(k=>k.startsWith('safahat-')).sort();
  return {stores:[...db.objectStoreNames],docs:docs.length,annots:d?d.pages[0].annots:null,pages:d?d.pages.length:0,srcBytes:d?d.sources.reduce((a,s)=>a+(s.bytes.length||s.bytes.byteLength||0),0):0,keys};}"""

async def run(site, profile, fn):
    R.port_free(); srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(R.PORT)], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            ctx = await p.chromium.launch_persistent_context(profile, viewport={'width': 1024, 'height': 1366})
            m = await ctx.new_page(); errs = []; m.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await m.goto(R.BASE + 'index-qa.html'); await m.wait_for_timeout(2500)
            out = await fn(m); out['errors'] = errs[:3]; await ctx.close(); return out
    finally: srv.terminate(); srv.wait()

async def main():
    pdf = os.path.join(R.SITE, 'qa-3.pdf'); R.make_pdf(pdf)
    for s in (BASE_SITE, NEW_SITE):
        if os.path.abspath(os.path.join(s, 'qa-3.pdf')) != os.path.abspath(pdf): shutil.copyfile(pdf, os.path.join(s, 'qa-3.pdf'))
    prof = tempfile.mkdtemp(prefix='safahat-compat-')
    async def make(m):
        await m.evaluate("localStorage.setItem('safahat-mathdir','rtl');localStorage.setItem('safahat-language','ar')")
        await R.load_pdf(m, os.path.join(BASE_SITE, 'qa-3.pdf'))
        made = await m.evaluate(MAKE); back = await m.evaluate(READ); return {'made': made, 'stored': back}
    a = await run(BASE_SITE, prof, make)
    async def reopen(m):
        r = await m.evaluate(READ)
        lib = await m.evaluate("document.querySelectorAll('.lcard,.lrow').length")
        r['libraryItemsShown'] = lib
        # open the build-22 document in the branch and draw it
        cards = m.locator('.lcard .lthumb, .lrow .lrmain')
        opened = 0
        for i in range(await cards.count()):
            await cards.nth(i).click(); await m.wait_for_timeout(2500)
            n = await m.evaluate("__t.S.pages.length&&__t.S.pages[0].annots.length")
            if n == 8: opened = n; break
            await m.evaluate("history.back&&0")
        r['openedInBranchAnnotations'] = opened
        r['drawn'] = await m.evaluate("(()=>{const c=document.querySelector('.ov');if(!c)return 0;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=4)if(d[i])k++;return k})()")
        return r
    b = await run(NEW_SITE, prof, reopen)
    same = a['stored']['annots'] == b['annots'] and a['stored']['keys'] == b['keys'] and a['stored']['srcBytes'] == b['srcBytes']
    ok = b.get('openedInBranchAnnotations') == 8 and b.get('drawn', 0) > 1000 and same and a['stored']['annots'] is not None and len(a['stored']['annots']) == 8 and not a['errors'] and not b['errors']
    res = {'status': 'PASS' if ok else 'FAIL', 'build22_saved_annotations': len(a['stored']['annots'] or []), 'branch_read_annotations': len(b['annots'] or []),
           'identical_annotations': a['stored']['annots'] == b['annots'], 'pdf_bytes_same': a['stored']['srcBytes'] == b['srcBytes'], 'storage_keys': b['keys'],
           'stores': b['stores'], 'library_docs': b['docs'], 'library_items_shown': b['libraryItemsShown'], 'opened_in_branch_annotations': b.get('openedInBranchAnnotations'), 'ink_pixels_drawn': b.get('drawn'), 'errors': a['errors'] + b['errors']}
    json.dump(res, open(os.path.join(R.OUTD, 'data-compat.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False)); shutil.rmtree(prof, ignore_errors=True)
if __name__ == '__main__': asyncio.run(main())
