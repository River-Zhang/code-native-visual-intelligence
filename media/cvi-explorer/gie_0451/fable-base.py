S = 1.7
AX = 300.0
AY = 205.0

src = input_rgb.astype(np.float64)
ys_g, xs_g = np.mgrid[0:H, 0:W]
PX = xs_g + 0.5
PY = ys_g + 0.5

def inpoly(px, py, poly):
    inside = np.zeros(px.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if y1 == y2:
            continue
        cond = ((y1 > py) != (y2 > py))
        xint = (x2 - x1) * (py - y1) / (y2 - y1) + x1
        inside ^= (cond & (px < xint))
    return inside

def dilate(m, n):
    m = m.copy()
    for _ in range(n):
        p = m.copy()
        p[1:] |= m[:-1]
        p[:-1] |= m[1:]
        p[:, 1:] |= m[:, :-1]
        p[:, :-1] |= m[:, 1:]
        m = p
    return m

def sample(sx, sy, m):
    xx = np.clip(sx[m] - 0.5, 0, W - 1.001)
    yy = np.clip(sy[m] - 0.5, 0, H - 1.001)
    x0 = np.floor(xx).astype(int)
    y0 = np.floor(yy).astype(int)
    fx = (xx - x0)[:, None]
    fy = (yy - y0)[:, None]
    c = (src[y0, x0] * (1 - fx) * (1 - fy) + src[y0, x0 + 1] * fx * (1 - fy)
         + src[y0 + 1, x0] * (1 - fx) * fy + src[y0 + 1, x0 + 1] * fx * fy)
    return c

cup_poly = [(106,160),(108,148),(113,133),(120,130),(132,136),(142,141),(205,139),(222,126),
            (234,123),(246,129),(252,139),(272,144),(284,152),(300,157),(318,170),(328,195),
            (326,220),(310,236),(274,248),(256,262),(234,280),(196,286),(150,281),(122,264),
            (106,232),(103,190)]
saucer_poly = [(0,272),(10,262),(45,241),(110,239),(260,236),(335,238),(372,245),(386,256),
               (380,274),(350,293),(290,309),(200,319),(100,321),(40,309),(8,288)]
cx0, cy0 = 193.0, 280.0
saucer_exp = [(cx0 + (x - cx0) * 1.04, cy0 + (y - cy0) * 1.04) for (x, y) in saucer_poly]

r_ch = src[:, :, 0]
g_ch = src[:, :, 1]
b_ch = src[:, :, 2]
valid = (xs_g >= 262) & (ys_g < 256) & (~((xs_g < 388) & (ys_g >= 236)))
skin_all = (r_ch > 120) & (r_ch > g_ch + 15) & (r_ch > b_ch + 20) & valid
hand_mask = dilate(skin_all, 4) & valid
src_skin = dilate(skin_all, 3)

out = src.copy()
changed = np.zeros((H, W), dtype=bool)

table = src[272:338, 432:508].reshape(-1, 3).mean(axis=0)

# erase original saucer area with table colour
m = inpoly(PX, PY, saucer_exp) & (PY >= 236)
out[m] = table
changed |= m

# inverse mapping coordinates
SX = AX + (PX - AX) / S
SY = AY + (PY - AY) / S

# enlarged saucer
m = inpoly(SX, SY, saucer_poly)
out[m] = sample(SX, SY, m)
changed |= m

# enlarged cup
m = inpoly(SX, SY, cup_poly)
out[m] = sample(SX, SY, m)
ix = np.clip(np.floor(SX).astype(int), 0, W - 1)
iy = np.clip(np.floor(SY).astype(int), 0, H - 1)
skin_here = m & src_skin[iy, ix]
out[skin_here] = (14, 14, 16)
changed |= m

# paint changed regions in 2x2 blocks
cb = changed.reshape(H // 2, 2, W // 2, 2).any(axis=(1, 3))
mean_blk = out.reshape(H // 2, 2, W // 2, 2, 3).mean(axis=(1, 3))
idx = np.argwhere(cb)
for k in range(len(idx)):
    by = int(idx[k][0])
    bx = int(idx[k][1])
    c = mean_blk[by, bx]
    col = (int(max(0, min(255, c[0]))), int(max(0, min(255, c[1]))), int(max(0, min(255, c[2]))))
    x0 = bx * 2
    y0 = by * 2
    canvas.stroke([(x0 + 0.5, y0 + 1.0), (x0 + 1.5, y0 + 1.0)], col, width=2.3, opacity=1)

# restore the original (small) hand on top, pixel by pixel
hy, hx = np.nonzero(hand_mask)
for k in range(len(hy)):
    y = int(hy[k])
    x = int(hx[k])
    if not cb[y // 2, x // 2]:
        continue
    c = src[y, x]
    col = (int(c[0]), int(c[1]), int(c[2]))
    canvas.stroke([(x + 0.2, y + 0.5), (x + 0.8, y + 0.5)], col, width=1.4, opacity=1)
