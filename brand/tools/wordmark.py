"""Turns the wordmarks into vector outlines (no font needed to view them) from Readex Pro, the app's display face.
Arabic joining is applied from the font's own init/medi/fina tables; Latin uses the font's kerning plus tracking."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
FD = '/home/claude/safahat/app/fonts/readex-pro/files/'
def singles(font, tag):
    g = font['GSUB'].table; m = {}
    for fr in g.FeatureList.FeatureRecord:
        if fr.FeatureTag != tag: continue
        for li in fr.Feature.LookupListIndex:
            lk = g.LookupList.Lookup[li]
            for st in lk.SubTable:
                if lk.LookupType == 7: st = st.ExtSubTable
                if hasattr(st, 'mapping'): m.update(st.mapping)
    return m
NONJOIN_LEFT = set('اأإآدذرزوؤة')   # letters that never join to the following letter
def shape_ar(font, text):
    cm = font.getBestCmap(); F = {t: singles(font, t) for t in ('init', 'medi', 'fina')}
    out = []; n = len(text)
    for i, ch in enumerate(text):
        g = cm[ord(ch)]
        prev = i > 0 and text[i-1] not in NONJOIN_LEFT and text[i-1] != ' '
        nxt = i < n-1 and ch not in NONJOIN_LEFT and text[i+1] != ' '
        form = 'medi' if prev and nxt else 'init' if nxt else 'fina' if prev else None
        if form: g = F[form].get(g, g)
        out.append(g)
    return out[::-1]   # visual order, left to right
def kern(font, a, b):
    try:
        gp = font['GPOS'].table
    except KeyError: return 0
    v = 0
    for fr in gp.FeatureList.FeatureRecord:
        if fr.FeatureTag != 'kern': continue
        for li in fr.Feature.LookupListIndex:
            lk = gp.LookupList.Lookup[li]
            for st in lk.SubTable:
                if lk.LookupType == 9: st = st.ExtSubTable
                if getattr(st, 'LookupType', 2) != 2 and lk.LookupType not in (2, 9): continue
                if not hasattr(st, 'Format'): continue
                cov = st.Coverage.glyphs
                if a not in cov: continue
                if st.Format == 1:
                    ps = st.PairSet[cov.index(a)]
                    for pv in ps.PairValueRecord:
                        if pv.SecondGlyph == b and pv.Value1 and getattr(pv.Value1, 'XAdvance', 0): return pv.Value1.XAdvance
                else:
                    c1 = st.ClassDef1.classDefs.get(a, 0); c2 = st.ClassDef2.classDefs.get(b, 0)
                    r = st.Class1Record[c1].Class2Record[c2]
                    if r.Value1 and getattr(r.Value1, 'XAdvance', 0): return r.Value1.XAdvance
    return v
def path(fontfile, glyphs, track=0, use_kern=True):
    font = TTFont(fontfile); gs = font.getGlyphSet(); x = 0; d = []; bp = BoundsPen(gs)
    for i, g in enumerate(glyphs):
        if g == 'space': x += font['hmtx'][g][0] + track; continue
        sp = SVGPathPen(gs); gs[g].draw(TransformPen(sp, (1, 0, 0, -1, x, 0))); d.append(sp.getCommands())
        gs[g].draw(TransformPen(bp, (1, 0, 0, 1, x, 0)))
        x += font['hmtx'][g][0] + track
        if use_kern and i < len(glyphs)-1: x += kern(font, g, glyphs[i+1])
    return ' '.join(d), bp.bounds, font['head'].unitsPerEm, font
def latin(text, weight=700, track=0):
    font = TTFont(FD + f'readex-pro-latin-{weight}-normal.woff'); cm = font.getBestCmap()
    return path(FD + f'readex-pro-latin-{weight}-normal.woff', [cm[ord(c)] for c in text], track)
def arabic(text, weight=700):
    font = TTFont(FD + f'readex-pro-arabic-{weight}-normal.woff')
    return path(FD + f'readex-pro-arabic-{weight}-normal.woff', shape_ar(font, text), 0, use_kern=False)
if __name__ == '__main__':
    for nm, (d, b, u, _) in {'ar': arabic('صفحات'), 'en': latin('SAFAHAT', 700, 60), 'pro': latin('PRO', 500, 120)}.items():
        w, h = b[2]-b[0], b[3]-b[1]
        open(f'/tmp/wm-{nm}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]-20} {-b[3]-20} {w+40} {h+40}" width="{(w+40)/4}" height="{(h+40)/4}"><rect x="{b[0]-20}" y="{-b[3]-20}" width="{w+40}" height="{h+40}" fill="#fff"/><path d="{d}" fill="#0b1a4a"/></svg>')
        print(nm, b)
