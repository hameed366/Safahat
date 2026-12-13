"""SAFAHAT PRO brand kit generator.
Every icon, splash and logo is made from the approved icon (brand/src/SAFAHAT-PRO-Original-Icon.png) through the
masters made by extract.py; the mark is scaled and placed, never redrawn.
usage: python3 brand/tools/build_kit.py   (from the repo root)"""
import os, json, base64, io, shutil, subprocess, sys
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); import wordmark as WM

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = os.path.join(ROOT, 'brand'); M = os.path.join(B, 'masters'); K = os.path.join(B, 'SAFAHAT-PRO-BRAND-KIT')
# ---------------------------------------------------------------- colours (taken from the icon itself)
C = dict(navy950='#050b24', navy900='#0a1640', navy800='#0f1f55', navy700='#163070', royal700='#163f95', royal600='#1d4fb8',
         royal500='#2e64d6', royal300='#7ea3ff', gold700='#8a5d17', gold600='#a8741f', gold500='#d9a441', gold300='#f5c872',
         paper50='#fbf7f0', paper100='#f7f0e4', paper200='#f5e7d3', ink='#0d1530', slate='#5a6382')
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgba(img):  # cv2 BGRA float -> PIL RGBA
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[:, :, [2, 1, 0, 3]], 'RGBA')
def save(pil, path, size=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if size: pil = pil.resize((size, size) if isinstance(size, int) else size, Image.LANCZOS)
    pil.save(path, optimize=False); return path
def solid(w, h, col, a=255): return np.dstack([np.full((h, w), c, np.float32) for c in hexrgb(col)[::-1]] + [np.full((h, w), a, np.float32)])
def over(dst, src, x, y):
    """alpha-composite BGRA float src onto dst at integer x,y (clipped)"""
    h, w = src.shape[:2]; H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x+w), min(H, y+h)
    if x1 <= x0 or y1 <= y0: return dst
    s = src[y0-y:y1-y, x0-x:x1-x]; d = dst[y0:y1, x0:x1]
    sa = s[:, :, 3:]/255; da = d[:, :, 3:]/255; oa = sa + da*(1-sa)
    rgb = (s[:, :, :3]*sa + d[:, :, :3]*da*(1-sa)) / np.maximum(oa, 1e-6)
    dst[y0:y1, x0:x1] = np.dstack([rgb, oa*255]); return dst
def resize(img, w, h): return cv2.resize(img, (int(round(w)), int(round(h))), interpolation=cv2.INTER_AREA if w < img.shape[1] else cv2.INTER_CUBIC)
def shadow(alpha, blur, dy, op, col='#000000'):
    a = cv2.GaussianBlur(alpha, (0, 0), blur) * op
    a = np.roll(a, int(dy), 0)
    return np.dstack([np.full(alpha.shape, c, np.float32) for c in hexrgb(col)[::-1]] + [a*255])

FULL = cv2.imread(f'{M}/icon-fullbleed.png').astype(np.float32)                 # 1254² opaque
FULL = np.dstack([FULL, np.full(FULL.shape[:2], 255, np.float32)])
ROUND = cv2.imread(f'{M}/icon-rounded.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
MARK = cv2.imread(f'{M}/mark.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
BG = cv2.imread(f'{M}/bg.png').astype(np.float32); BG = np.dstack([BG, np.full(BG.shape[:2], 255, np.float32)])
MH, MW = MARK.shape[:2]

def mark_on(size, bg, mark_h, cx=.5, cy=.5, sh=True, mark=None):
    """the mark centred (optically: its box centre) on a background, with a soft contact shadow"""
    mark = MARK if mark is None else mark
    img = bg.copy(); h = mark_h; w = h * mark.shape[1] / mark.shape[0]
    mk = resize(mark, w, h); x, y = int(round(size[0]*cx - w/2)), int(round(size[1]*cy - h/2))
    if sh:
        pad = int(h*.12); a = np.zeros((mk.shape[0]+2*pad, mk.shape[1]+2*pad), np.float32); a[pad:-pad, pad:-pad] = mk[:, :, 3]/255
        img = over(img, shadow(a, h*.035, h*.03, .45, '#01061a'), x-pad, y-pad)
    return over(img, mk, x, y)

# ---------------------------------------------------------------- monochrome mark (keeps the S readable in one colour)
def mono_mark():
    a = MARK[:, :, 3]/255; L = cv2.cvtColor(MARK[:, :, :3].astype(np.uint8), cv2.COLOR_BGR2GRAY)/255
    m = ((a > .5) & (L > .45)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    # small holes (specks of shading) are filled; only the real gaps between ribbon and pages stay open
    inv = (1 - m).astype(np.uint8); n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, 4)
    for i in range(1, n2):
        if st2[i, cv2.CC_STAT_AREA] < m.size*.004: m[lab2 == i] = 1
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > m.size*.002: keep |= (lab == i).astype(np.uint8)
    s = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.6); s = np.clip((s-.5)*3+.5, 0, 1)
    return np.dstack([np.full(s.shape, 255, np.float32)]*3 + [s*255])
MONO = mono_mark()

def tint(mark, col):
    out = mark.copy(); r, g, b = hexrgb(col); out[:, :, 0], out[:, :, 1], out[:, :, 2] = b, g, r; return out
def gray(mark):
    g = cv2.cvtColor(mark[:, :, :3].astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = np.clip((g-40)*1.15+40, 0, 255); return np.dstack([g, g, g, mark[:, :, 3]])

files = []
def out(rel, pil, size=None): p = save(pil, os.path.join(K, rel), size); files.append(rel); return p

# ---------------------------------------------------------------- master icons and appearance variants (1024)
S = 1024
icon_default = resize(FULL, S, S)
paper = np.dstack([solid(S, S, C['paper100'])[:, :, :3] * 1, np.full((S, S), 255, np.float32)])
gy, gx = np.mgrid[0:S, 0:S].astype(np.float32)
v = np.clip(1 - ((gx-S*.35)**2 + (gy-S*.28)**2)**.5 / (S*1.2), 0, 1)[:, :, None]          # soft light from the top
paper[:, :, :3] = paper[:, :, :3]*(.94+.06*v) + np.array(hexrgb(C['paper50'])[::-1], np.float32)*0
icon_light = mark_on((S, S), paper, S*.795*MH/max(MH, MW)*1.0)
dark = np.dstack([solid(S, S, C['navy950'])[:, :, :3] + 0, np.full((S, S), 255, np.float32)])
dark[:, :, :3] = dark[:, :, :3] + 10*v
icon_dark = mark_on((S, S), dark, S*.795)
icon_dark_clear = mark_on((S, S), np.zeros((S, S, 4), np.float32), S*.795)                   # iOS dark: system draws the dark backdrop
icon_tinted = mark_on((S, S), np.dstack([np.zeros((S, S, 3), np.float32), np.full((S, S), 255, np.float32)]), S*.795, mark=gray(MARK), sh=False)
for nm, im in [('default', icon_default), ('light', icon_light), ('dark', icon_dark), ('dark-transparent', icon_dark_clear), ('tinted', icon_tinted)]:
    p = rgba(im); out(f'icons/master/safahat-pro-icon-{nm}-1024.png', p if nm == 'dark-transparent' else p.convert('RGB'))
out('icons/master/safahat-pro-icon-rounded-1024.png', rgba(resize(ROUND, S, S)))
out('icons/master/safahat-pro-icon-original-1254.png', Image.open(f'{B}/src/SAFAHAT-PRO-Original-Icon.png'))
out('icons/master/safahat-pro-mark.png', rgba(MARK))
out('icons/master/safahat-pro-mark-mono-white.png', rgba(MONO))
out('icons/master/safahat-pro-mark-mono-navy.png', rgba(tint(MONO, C['navy900'])))
out('icons/master/safahat-pro-mark-mono-gold.png', rgba(tint(MONO, C['gold500'])))

# ---------------------------------------------------------------- iOS / iPadOS (Xcode single-size + full legacy set)
ios = 'icons/ios/AppIcon.appiconset'
out(f'{ios}/AppIcon-1024.png', rgba(icon_default).convert('RGB'))
out(f'{ios}/AppIcon-1024-dark.png', rgba(icon_dark_clear))
out(f'{ios}/AppIcon-1024-tinted.png', rgba(icon_tinted).convert('RGB'))
legacy = [('iphone', 20, [2, 3]), ('iphone', 29, [2, 3]), ('iphone', 40, [2, 3]), ('iphone', 60, [2, 3]),
          ('ipad', 20, [1, 2]), ('ipad', 29, [1, 2]), ('ipad', 40, [1, 2]), ('ipad', 76, [1, 2]), ('ipad', 83.5, [2])]
imgs = [{'filename': 'AppIcon-1024.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'},
        {'appearances': [{'appearance': 'luminosity', 'value': 'dark'}], 'filename': 'AppIcon-1024-dark.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'},
        {'appearances': [{'appearance': 'luminosity', 'value': 'tinted'}], 'filename': 'AppIcon-1024-tinted.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'}]
json.dump({'images': imgs, 'info': {'author': 'safahat-brand-kit', 'version': 1}}, open(os.path.join(K, ios, 'Contents.json'), 'w'), indent=2); files.append(f'{ios}/Contents.json')
lg = []
for idiom, pt, scales in legacy:
    for sc in scales:
        px = int(round(pt*sc)); fn = f'Icon-{pt:g}@{sc}x.png'
        out(f'icons/ios/legacy-sizes/{fn}', rgba(icon_default).convert('RGB'), px)
        lg.append({'filename': fn, 'idiom': idiom, 'scale': f'{sc}x', 'size': f'{pt:g}x{pt:g}'})
lg.append({'filename': 'AppIcon-1024.png', 'idiom': 'ios-marketing', 'scale': '1x', 'size': '1024x1024'})
out('icons/ios/legacy-sizes/AppIcon-1024.png', rgba(icon_default).convert('RGB'))
json.dump({'images': lg, 'info': {'author': 'safahat-brand-kit', 'version': 1}}, open(os.path.join(K, 'icons/ios/legacy-sizes/Contents.json'), 'w'), indent=2)
out('store/app-store-1024.png', rgba(icon_default).convert('RGB'))

# ---------------------------------------------------------------- Android: legacy, round, adaptive (fg/bg/monochrome), Play
A = 1024                        # = 108 dp; the safe circle is 66 dp (626 px)
fg = mark_on((A, A), np.zeros((A, A, 4), np.float32), A*.50)
bgA = resize(BG, A, A)
mono_fg = mark_on((A, A), np.zeros((A, A, 4), np.float32), A*.50, mark=MONO, sh=False)
dens = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
def circle(im):
    s = im.shape[0]; m = np.zeros((s*4, s*4), np.uint8); cv2.circle(m, (s*2, s*2), s*2-2, 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (s, s), interpolation=cv2.INTER_AREA).astype(np.float32)/255; o = im.copy(); o[:, :, 3] *= m; return o
def squircle_mask(s, r=.2237):
    m = np.zeros((s*4, s*4), np.uint8); R = int(s*4*r); S4 = s*4
    cv2.rectangle(m, (R, 0), (S4-R, S4), 255, -1); cv2.rectangle(m, (0, R), (S4, S4-R), 255, -1)
    for c in [(R, R), (S4-R, R), (R, S4-R), (S4-R, S4-R)]: cv2.circle(m, c, R, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (s, s), interpolation=cv2.INTER_AREA).astype(np.float32)/255
legacy_and = over(bgA.copy(), fg, 0, 0)
legacy_and = legacy_and[int(A*.0926):int(A*.9074), int(A*.0926):int(A*.9074)]            # the 88 dp the launcher shows
lsq = legacy_and.copy(); lsq[:, :, 3] *= squircle_mask(lsq.shape[0], .18)
for d, k in dens.items():
    out(f'icons/android/res/mipmap-{d}/ic_launcher.png', rgba(lsq), int(48*k))
    out(f'icons/android/res/mipmap-{d}/ic_launcher_round.png', rgba(circle(legacy_and)), int(48*k))
    out(f'icons/android/res/mipmap-{d}/ic_launcher_foreground.png', rgba(fg), int(108*k))
    out(f'icons/android/res/mipmap-{d}/ic_launcher_background.png', rgba(bgA), int(108*k))
    out(f'icons/android/res/mipmap-{d}/ic_launcher_monochrome.png', rgba(mono_fg), int(108*k))
adaptive = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>
</adaptive-icon>
'''
for nm in ['ic_launcher', 'ic_launcher_round']:
    p = os.path.join(K, f'icons/android/res/mipmap-anydpi-v26/{nm}.xml'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(adaptive); files.append(os.path.relpath(p, K))
out('icons/android/play-store-512.png', rgba(over(bgA.copy(), fg, 0, 0)).convert('RGB'), 512)
out('icons/android/adaptive-foreground-1024.png', rgba(fg)); out('icons/android/adaptive-background-1024.png', rgba(bgA).convert('RGB'))
out('icons/android/adaptive-monochrome-1024.png', rgba(mono_fg))

# ---------------------------------------------------------------- web / PWA
web_icon = resize(ROUND, 1024, 1024)                       # browsers show the icon as it is: keep its own rounded square
for s in [16, 32, 48, 64, 96, 128, 192, 256, 384, 512]:
    # the smallest sizes use a tighter crop so the S stays readable
    if s <= 48:
        src = mark_on((1024, 1024), resize(FULL, 1024, 1024), 1024*.90, sh=False); src[:, :, 3] = 255*squircle_mask(1024, .22)
        out(f'icons/web/favicon-{s}.png', rgba(src), s)
    else:
        out(f'icons/web/icon-{s}.png', rgba(web_icon), s)
out('icons/web/apple-touch-icon.png', rgba(icon_default).convert('RGB'), 180)
mask_src = mark_on((1024, 1024), resize(BG, 1024, 1024), 1024*.56)                     # maskable: mark inside the 80 % safe zone
out('icons/web/icon-maskable-512.png', rgba(mask_src).convert('RGB'), 512)
out('icons/web/icon-maskable-192.png', rgba(mask_src).convert('RGB'), 192)
out('icons/web/icon-monochrome-512.png', rgba(mark_on((1024, 1024), np.zeros((1024, 1024, 4), np.float32), 1024*.56, mark=MONO, sh=False)), 512)
ico = [Image.open(os.path.join(K, f'icons/web/favicon-{s}.png')) for s in (16, 32, 48)]
ico[2].save(os.path.join(K, 'icons/web/favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)]); files.append('icons/web/favicon.ico')

# ---------------------------------------------------------------- splash (native, 2732², the mark centred, safe for every aspect ratio)
SP = 2732
def splash(base_col, glow):
    img = np.dstack([solid(SP, SP, base_col)[:, :, :3], np.full((SP, SP), 255, np.float32)])
    yy, xx = np.mgrid[0:SP, 0:SP].astype(np.float32); r = ((xx-SP/2)**2 + (yy-SP*.47)**2)**.5/(SP*.42)
    g = np.clip(1-r, 0, 1)**2; img[:, :, :3] += np.array(hexrgb(glow)[::-1], np.float32)*g[:, :, None]*.55
    return mark_on((SP, SP), img, SP*.20, cy=.48)
out('splash/splash-2732.png', rgba(splash(C['navy900'], '#1b3f9c')).convert('RGB'))
out('splash/splash-dark-2732.png', rgba(splash(C['navy950'], '#122a6e')).convert('RGB'))
out('splash/splash-light-2732.png', rgba(mark_on((SP, SP), np.dstack([solid(SP, SP, C['paper100'])[:, :, :3], np.full((SP, SP), 255, np.float32)]), SP*.20, cy=.48)).convert('RGB'))

# ---------------------------------------------------------------- logos (SVG with outlined text + PNG)
def b64png(im, size):
    bio = io.BytesIO(); rgba(resize(im, size, size)).save(bio, 'PNG'); return base64.b64encode(bio.getvalue()).decode()
ICON_B64 = b64png(ROUND, 384)
def logo(kind, theme):
    ink = C['navy900'] if theme == 'light' else C['paper50']; gold = C['gold600'] if theme == 'light' else C['gold300']
    bgc = C['paper50'] if theme == 'light' else C['navy950']
    if kind == 'en':
        d1, b1, *_ = WM.latin('SAFAHAT', 700, 70); d2, b2, *_ = WM.latin('PRO', 500, 160)
        cap = 716; icon = 1160; gap = 300; x1 = icon + gap; w1 = b1[2]; x2 = x1 + w1 + 260; w2 = b2[2]
        W = x2 + w2 + 40; H = icon; base = H/2 + cap/2
        text = (f'<path transform="translate({x1} {base})" d="{d1}" fill="{ink}"/>'
                f'<path transform="translate({x2} {base}) scale(.72) translate(0 0)" d="{d2}" fill="{gold}"/>')
        W = x2 + w2*.72 + 40
        iconx = 0
    else:
        d1, b1, *_ = WM.arabic('صفحات', 700)
        icon = 1160; gap = 300; w1 = b1[2]-b1[0]; W = w1 + gap + icon + 40; H = icon
        base = H/2 + 300
        text = f'<path transform="translate({40-b1[0]} {base})" d="{d1}" fill="{ink}"/>'
        iconx = W - icon
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W:.0f} {H}" width="{W/10:.0f}" height="{H/10:.0f}" role="img" aria-label="{"SAFAHAT PRO" if kind=="en" else "صفحات"}">'
           f'<image x="{iconx}" y="0" width="{icon}" height="{icon}" xlink:href="data:image/png;base64,{ICON_B64}"/>{text}</svg>')
    nm = f'logos/safahat-pro-logo-{"en" if kind=="en" else "ar"}-on-{theme}'
    p = os.path.join(K, nm + '.svg'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(svg); files.append(nm + '.svg')
    for h in (256, 512):
        subprocess.run(['rsvg-convert', '-h', str(h), p, '-o', os.path.join(K, f'{nm}-{h}.png')], check=True); files.append(f'{nm}-{h}.png')
    # preview on its own background
    subprocess.run(['rsvg-convert', '-h', '200', '-b', bgc, p, '-o', f'/tmp/bk/{os.path.basename(nm)}.png'], check=True)
for k in ('en', 'ar'):
    for t in ('light', 'dark'): logo(k, t)
# wordmarks alone
for nm, (d, b, *_ ), col in [('wordmark-en-navy', WM.latin('SAFAHAT', 700, 70), C['navy900']), ('wordmark-ar-navy', WM.arabic('صفحات', 700), C['navy900']),
                             ('wordmark-en-ivory', WM.latin('SAFAHAT', 700, 70), C['paper50']), ('wordmark-ar-ivory', WM.arabic('صفحات', 700), C['paper50'])]:
    w, h = b[2]-b[0], b[3]-b[1]
    open(os.path.join(K, f'logos/{nm}.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]} {-b[3]} {w} {h}" width="{w/10:.0f}" height="{h/10:.0f}"><path d="{d}" fill="{col}"/></svg>'); files.append(f'logos/{nm}.svg')

# ---------------------------------------------------------------- tokens
tokens = {'color': {k: v for k, v in C.items()},
          'semantic': {'light': {'bg': '#f4f5f9', 'surface': '#ffffff', 'raise': '#f8f9fc', 'ink': C['ink'], 'muted': C['slate'], 'line': '#e1e5ef', 'line-strong': '#c9cfdf',
                                 'accent': C['royal600'], 'accent-strong': C['royal700'], 'accent-ink': '#ffffff', 'accent-soft': '#e6edfb',
                                 'brand-gold': C['gold500'], 'brand-gold-ink': '#241604', 'chrome': C['navy900'], 'chrome-2': '#0f1f52', 'chrome-ink': '#eef1fa', 'chrome-muted': '#9aa5c6', 'chrome-line': '#1c2b5e'},
                       'dark': {'bg': '#070c1f', 'surface': '#0f1730', 'raise': '#0b1228', 'ink': '#e7eaf5', 'muted': '#97a1c0', 'line': '#1d2747', 'line-strong': '#2b3760',
                                'accent': C['royal300'], 'accent-strong': C['royal300'], 'accent-ink': '#06102e', 'accent-soft': '#16224a',
                                'brand-gold': C['gold300'], 'brand-gold-ink': '#241604', 'chrome': C['navy950'], 'chrome-2': '#0a1333', 'chrome-ink': '#e7eaf5', 'chrome-muted': '#8792b5', 'chrome-line': '#16204a'}},
          'font': {'display': '"Readex Pro","IBM Plex Sans Arabic",Tahoma,sans-serif', 'body': '"IBM Plex Sans Arabic","Segoe UI",Tahoma,Arial,sans-serif',
                   'math': '"Amiri",serif', 'scale': [12, 13, 14, 16, 19, 24, 32, 44]},
          'radius': {'sm': 8, 'md': 12, 'lg': 18, 'icon': '22.37%'},
          'motion': {'fast': '120ms', 'base': '200ms', 'slow': '360ms', 'ease-out': 'cubic-bezier(.2,.8,.2,1)', 'ease-in-out': 'cubic-bezier(.65,0,.35,1)', 'reduced-motion': 'opacity only, no movement'},
          'touch': {'min-target': '44px'}}
os.makedirs(os.path.join(K, 'tokens'), exist_ok=True)
json.dump(tokens, open(os.path.join(K, 'tokens/safahat-pro-tokens.json'), 'w', encoding='utf8'), indent=2, ensure_ascii=False); files.append('tokens/safahat-pro-tokens.json')
css = [':root{'] + [f'  --sp-{k}:{v};' for k, v in C.items()] + \
      [f'  --{k}:{v};' for k, v in tokens['semantic']['light'].items()] + \
      ['  --f-display:' + tokens['font']['display'] + ';', '  --f-body:' + tokens['font']['body'] + ';',
       '  --dur-fast:120ms; --dur:200ms; --dur-slow:360ms; --ease-out:cubic-bezier(.2,.8,.2,1); --ease-io:cubic-bezier(.65,0,.35,1);', '}',
       '@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){'] + [f'  --{k}:{v};' for k, v in tokens['semantic']['dark'].items()] + ['  color-scheme:dark}}',
       ':root[data-theme="dark"]{'] + [f'  --{k}:{v};' for k, v in tokens['semantic']['dark'].items()] + ['  color-scheme:dark}',
       '@media (prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;transition-duration:.01ms!important}}']
open(os.path.join(K, 'tokens/safahat-pro-tokens.css'), 'w').write('\n'.join(css) + '\n'); files.append('tokens/safahat-pro-tokens.css')

# ---------------------------------------------------------------- previews: legibility at the smallest sizes, masks, home screen
def pv_sizes():
    sizes = [16, 20, 29, 32, 40, 48, 60, 76, 120, 180]
    W = sum(sizes) + 30*len(sizes) + 30; H = 240
    can = Image.new('RGB', (W*2, H), (247, 240, 228)); dk = Image.new('RGB', (W, H), (12, 14, 22)); can.paste(dk, (W, 0))
    x = 30
    for s in sizes:
        src = Image.open(os.path.join(K, 'icons/web/favicon-32.png' if s <= 32 else 'icons/master/safahat-pro-icon-rounded-1024.png'))
        if s <= 48: src = Image.open(os.path.join(K, f'icons/web/favicon-48.png'))
        im = src.resize((s, s), Image.LANCZOS)
        for off in (0, W): can.paste(im, (x+off, 120 - s//2), im)
        x += s + 30
    return can
out('previews/icon-small-sizes.png', pv_sizes())
def pv_masks():
    t = 300; can = Image.new('RGB', (t*5+60*6, t+120), (236, 238, 244)); x = 60
    vp = lambda im: im[A//6:A-A//6, A//6:A-A//6]          # what the launcher shows: the middle 72 dp of 108
    for im in [rgba(icon_default), rgba(icon_default), rgba(vp(over(bgA.copy(), fg, 0, 0))), rgba(vp(over(bgA.copy(), fg, 0, 0))), rgba(vp(over(np.dstack([solid(A, A, '#26324f')[:, :, :3], np.full((A, A), 255, np.float32)]), tint(mono_fg, '#c9d6ff'), 0, 0)))]:
        can.paste(im.resize((t, t), Image.LANCZOS), (x, 60), None); x += t + 60
    a = np.array(can); x = 60
    for kind in ['sq', 'none', 'circle', 'squircle', 'circle']:
        if kind == 'none': x += t + 60; continue
        m = squircle_mask(t) if kind in ('sq', 'squircle') else circle(np.dstack([np.zeros((t, t, 3), np.float32), np.full((t, t), 255, np.float32)]))[:, :, 3]/255
        reg = a[60:60+t, x:x+t].astype(np.float32); a[60:60+t, x:x+t] = (reg*m[:, :, None] + np.array([236, 238, 244])*(1-m[:, :, None])).astype(np.uint8); x += t + 60
    return Image.fromarray(a)
out('previews/icon-masks-ios-android-themed.png', pv_masks())
for f in sorted(os.listdir('/tmp/bk')):
    if f.startswith('safahat-pro-logo'): shutil.copy(f'/tmp/bk/{f}', os.path.join(K, 'previews', f.replace('.png', '-preview.png'))); files.append('previews/' + f.replace('.png', '-preview.png'))
print(len(files), 'files')
