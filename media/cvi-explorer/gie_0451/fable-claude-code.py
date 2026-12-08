S = 1.55
AX, AY = 260.0, 286.0
POLY = [(102,157),(103,152),(107,147),(110,144),(112,138),(116,132),(121,130),(128,130),(134,132),
        (140,135),(148,139),(160,139),(180,138),(196,137),(203,134),(210,128),(216,124),(224,122.5),
        (232,124),(238,128),(243,134),(249,139),(258,141),(266,143),(272,146),(276,150),(277.5,156),
        (277.5,185),(276.5,198),(275,210),(272.5,222),(270.5,234),(268,244),(263,255),(256,265),
        (248,273),(238,279),(226,283),(210,285.5),(180,285.5),(160,284),(147,280),(136,274),
        (127,265),(120,254),(116,246),(113,236),(111,226),(108.5,212),(106,198),(104,184),
        (102.5,170)]

def inside(px, py, poly):
    res = np.zeros(px.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if y1 == y2:
            continue
        cond = (y1 > py) != (y2 > py)
        xi = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
        res ^= cond & (px < xi)
    return res

src = input_rgb.astype(np.float64)
dpoly = [(AX + (x - AX) * S, AY + (y - AY) * S) for x, y in POLY]
xs = [p[0] for p in dpoly]; ys = [p[1] for p in dpoly]
bx0 = max(0, int(math.floor(min(xs))) - 1); bx1 = min(W - 1, int(math.ceil(max(xs))) + 1)
by0 = max(0, int(math.floor(min(ys))) - 1); by1 = min(H - 1, int(math.ceil(max(ys))) + 1)
gx, gy = np.meshgrid(np.arange(bx0, bx1 + 1), np.arange(by0, by1 + 1))
gx = gx.astype(np.float64); gy = gy.astype(np.float64)

# coverage by 4x4 supersampling
cov = np.zeros(gx.shape)
offs = [-0.375, -0.125, 0.125, 0.375]
for ox in offs:
    for oy in offs:
        cov += inside(gx + ox, gy + oy, dpoly)
cov /= 16.0

# source sampling (slightly pulled toward the cup centre to avoid background fringe)
CX, CY = 190.0, 208.0
DCX, DCY = AX + (CX - AX) * S, AY + (CY - AY) * S
S2 = S * 1.02
sx = CX + (gx - DCX) / S2
sy = CY + (gy - DCY) / S2
sx = np.clip(sx, 0, W - 1.001); sy = np.clip(sy, 0, H - 1.001)
ix = np.floor(sx).astype(int); iy = np.floor(sy).astype(int)
fx = (sx - ix)[..., None]; fy = (sy - iy)[..., None]
col = (src[iy, ix] * (1 - fx) * (1 - fy) + src[iy, ix + 1] * fx * (1 - fy)
       + src[iy + 1, ix] * (1 - fx) * fy + src[iy + 1, ix + 1] * fx * fy)

# keep the hand (skin) in front
r = src[:, :, 0]; g = src[:, :, 1]; b = src[:, :, 2]
skin = (r > 95) & (r - b > 30) & (r > g)
lo = (r > 70) & (r - b > 30) & (r > g + 15)
lo[154:, :] = False
skin = skin | lo
skin[:, :262] = False
sk = skin
cov[sk[by0:by1 + 1, bx0:bx1 + 1]] = 0.0

# fill the leftover sliver of the old cup (lower right) with saucer tones
opoly = [(CX + (x - CX) * 1.02, CY + (y - CY) * 1.02) for x, y in POLY]
oldm = inside(gx, gy, opoly)
rows = {}
for y in range(248, 290):
    j = y - by0
    if j < 0 or j >= oldm.shape[0]:
        continue
    idx = np.nonzero(oldm[j])[0]
    if len(idx) == 0:
        continue
    e = bx0 + int(idx.max())
    seg = src[y, e + 3:e + 12]
    rows[y] = (e, np.median(seg, axis=0))
for y in sorted(rows):
    j = y - by0
    e, c0 = rows[y]
    acc = np.zeros(3); n = 0
    for dy in (-2, -1, 0, 1, 2):
        if y + dy in rows:
            acc += rows[y + dy][1]; n += 1
    c = acc / n
    full = np.nonzero(cov[j] >= 0.97)[0]
    xe = bx0 + (int(full.max()) if len(full) else 0)
    for x in range(xe - 1, e + 3):
        i = x - bx0
        if i < 0 or i >= oldm.shape[1] or cov[j, i] >= 0.97:
            continue
        t = min(1.0, max(0.0, (x - xe) / max(1.0, e - xe)))
        f = 0.7 + 0.3 * t
        op = 1.0 if x <= e else (0.6 if x == e + 1 else 0.3)
        canvas.stroke([(x, y), (x, y)], tuple(c * f), 1, op)

TH = 2.0
hh, ww = cov.shape
for j in range(hh):
    y = by0 + j
    crow = cov[j]; row = col[j]
    i = 0
    while i < ww:
        c = crow[i]
        if c <= 0.03:
            i += 1
            continue
        if c < 0.97:
            x = bx0 + i
            canvas.stroke([(x, y), (x, y)], tuple(row[i]), 1, float(c))
            i += 1
            continue
        k = i + 1
        base = row[i]
        while k < ww and crow[k] >= 0.97 and np.abs(row[k] - base).max() < TH:
            k += 1
        m = row[i:k].mean(axis=0)
        canvas.stroke([(bx0 + i, y), (bx0 + k - 1, y)], tuple(m), 1, 1.0)
        i = k
