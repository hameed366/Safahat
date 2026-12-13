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
