"""Builds the clean masters from the approved icon (brand/src/SAFAHAT-PRO-Original-Icon.png):
  icon-fullbleed.png  square, no transparency, corners filled with the icon's own navy (what iOS/Android mask)
  icon-rounded.png    the original rounded square on transparency (web, store artwork, documents)
  mark.png            the gold-and-paper S on transparency (logos, splash, adaptive foreground)
  bg.png              the navy field alone (adaptive background)
The mark itself is never redrawn: its pixels are taken from the approved icon as they are."""
import cv2, numpy as np, sys, os
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
im = cv2.imread(src, cv2.IMREAD_COLOR).astype(np.float32)      # BGR
H, W = im.shape[:2]
lum = im.sum(2)
# the rounded square: everything connected to the image corners that is (near) black is outside
outside = np.zeros((H+2, W+2), np.uint8); blk = (lum < 30).astype(np.uint8)
ff = blk.copy()
for p in [(0,0),(W-1,0),(0,H-1),(W-1,H-1)]:
    cv2.floodFill(ff, outside, p, 2, loDiff=0, upDiff=0, flags=8)
shape = (ff != 2).astype(np.uint8)                              # 1 inside the rounded square
# the mark: paper and gold are bright and warm; the field is navy (red channel low)
R = im[:,:,2]
core = ((R > 120) & (cv2.erode(shape, np.ones((41,41), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0) == 1)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); core = (lab == big).astype(np.uint8)
for i in range(1, n):
    if i != big and st[i, cv2.CC_STAT_AREA] > 400:
        cx, cy = st[i, 0] + st[i, 2] / 2, st[i, 1] + st[i, 3] / 2
        if abs(cx / W - .5) < .4 and abs(cy / H - .5) < .4: core |= (lab == i).astype(np.uint8)   # separate page edges, never the rim
core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, np.ones((7,7), np.uint8))
fill = core.copy(); m2 = np.zeros((H+2, W+2), np.uint8); cv2.floodFill(fill, m2, (0,0), 1); solid = core | (1 - fill)
# background model: smooth fit of the navy field (inside the shape, away from the mark and its shadow and the rim)
far = cv2.dilate(solid, np.ones((61,61), np.uint8))
rimfree = cv2.erode(shape, np.ones((41,41), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
samp = (rimfree == 1) & (far == 0)
ys, xs = np.nonzero(samp); sel = np.random.default_rng(1).choice(len(ys), min(40000, len(ys)), replace=False); ys, xs = ys[sel], xs[sel]
def basis(x, y):
    x = x / W - .5; y = y / H - .5
    return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], -1)
A = basis(xs.astype(np.float32), ys.astype(np.float32))
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); B = basis(gx, gy)
bg = np.zeros_like(im)
for ch in range(3):
    v = im[ys, xs, ch]; coef, *_ = np.linalg.lstsq(A, v, rcond=None); bg[:,:,ch] = np.clip(B @ coef, np.percentile(v, 1), np.percentile(v, 90))
bg = np.clip(bg, 0, 255)
# a very light grain so large flat navy areas do not band
grain = np.random.default_rng(7).normal(0, 0.9, (H, W, 1)).astype(np.float32)
bgg = np.clip(bg + grain, 0, 255)
# full-bleed: the original inside (mark, shadow, glow), the fitted navy toward the edges (no rim, no black corners)
inner = cv2.erode(shape, np.ones((171,171), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)
inner = cv2.GaussianBlur(inner, (0,0), 30)[:,:,None]
full = bgg * (1 - inner) + im * inner
cv2.imwrite(f'{out}/icon-fullbleed.png', np.clip(full, 0, 255).astype(np.uint8))
cv2.imwrite(f'{out}/bg.png', bgg.astype(np.uint8))
# rounded original on transparency (antialiased edge from the luminance ramp at the border)
a = shape.astype(np.float32)
edge = cv2.GaussianBlur(a, (0,0), 1.0)
rgba = np.dstack([im, edge * 255]); cv2.imwrite(f'{out}/icon-rounded.png', np.clip(rgba, 0, 255).astype(np.uint8))
# mark alpha: solid inside, unmixed from the local navy at the border band
inner_s = cv2.erode(solid, np.ones((5,5), np.uint8)).astype(bool)
Rb = bg[:,:,2]
al = np.clip((R - Rb) / np.maximum(1, 205 - Rb), 0, 1)
al[inner_s] = 1
al[cv2.dilate(solid, np.ones((9,9), np.uint8)) == 0] = 0
al3 = al[:,:,None]
col = np.where(al3 > 0.02, (im - (1 - al3) * bg) / np.maximum(al3, 0.02), im)
mark = np.dstack([np.clip(col, 0, 255), al * 255]).astype(np.uint8)
ys, xs = np.nonzero(al > 0.01); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
cv2.imwrite(f'{out}/mark.png', mark[y0:y1, x0:x1])
print('shape inside', shape.mean().round(3), 'mark box', (x0, y0, x1, y1), 'mark centre in icon', ((x0+x1)/2/W, (y0+y1)/2/H), 'size', ((x1-x0)/W, (y1-y0)/H))
print('bg corners', bg[5,5], bg[5,W-5], bg[H-5,5], bg[H-5,W-5], 'centre', bg[H//2, W//2])
