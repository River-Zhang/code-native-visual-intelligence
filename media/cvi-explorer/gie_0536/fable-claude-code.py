src = input_rgb.astype(np.float64)
random.seed(7)
rs = np.random.RandomState(11)

X0, X1 = 244, 392      # horizontal extent of repaint (inclusive-exclusive)
Y0, Y1 = 58, 234       # vertical extent
XL, XR = 240.0, 394.0  # reference columns

# horizontal brightness shape of the bare wall, taken from clean rows above the painting
top = src[38:60, :, :].mean(axis=0)            # (W,3)
k = np.ones(9) / 9.0
tops = np.stack([np.convolve(top[:, c], k, mode='same') for c in range(3)], axis=1)
tl = tops[238:244].mean(axis=0)
tr = tops[392:398].mean(axis=0)
shape = (tops - tl) / np.maximum(tr - tl, 1e-3)
shape = np.clip(shape, -0.2, 1.2)

# left/right wall reference per row (smoothed vertically)
Lraw = src[:, 238:244, :].mean(axis=1)
Rraw = src[:, 392:398, :].mean(axis=1)
k2 = np.ones(7) / 7.0
Ls = np.stack([np.convolve(Lraw[:, c], k2, mode='same') for c in range(3)], axis=1)
Rs = np.stack([np.convolve(Rraw[:, c], k2, mode='same') for c in range(3)], axis=1)

YW = 221  # last row treated as plain wall

def wallcol(x, y):
    yy = min(y, YW)
    return Ls[yy] + shape[x] * (Rs[yy] - Ls[yy])

# vertical profile of wall base / dark gap / platform edge from the clean right side
prof = src[:, 386:397, :].mean(axis=1)         # (H,3)
W0 = prof[YW]
P235 = prof[235:238].mean(axis=0)

# platform colour per column from rows just below the painting
plat = src[235:238, :, :].mean(axis=0)
pl_ref = plat[279:286].mean(axis=0)
for x in range(0, 279):
    plat[x] = pl_ref
plats = np.stack([np.convolve(plat[:, c], np.ones(5) / 5.0, mode='same') for c in range(3)], axis=1)
plats[:281] = pl_ref

def rowval(r, x, y):
    if r <= YW:
        return wallcol(x, y)
    if r <= 229:
        return wallcol(x, y) * prof[r] / W0
    return plats[x] * prof[min(r, 240)] / P235

def bg(x, y):
    if y <= YW - 2:
        return wallcol(x, y)
    sh = 0.9 * (385.0 - x) / 137.0
    sh = max(0.0, min(1.0, sh))
    yy = y - sh
    r0 = int(math.floor(yy))
    f = yy - r0
    return rowval(r0, x, y) * (1 - f) + rowval(r0 + 1, x, y) * f

def clamp01(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)

for y in range(Y0, Y1):
    wy = clamp01((y - Y0 + 1) / 7.0)           # fade-in at the top
    for x in range(X0, X1):
        o = src[y, x]
        # region limits near the floor on the far left: keep the original base line
        if x < 256 and y >= 229:
            continue
        w = wy * clamp01((x - X0 + 1) / 8.0) * clamp01((X1 - x) / 6.0)
        if w <= 0:
            continue
        # preserve the foot that overlaps the painting
        if y >= 224 and x <= 281:
            d = o[0] - o[2]
            if x < 267 and y < 229:
                keep = clamp01((d - 22.0) / 8.0)
            else:
                keep = clamp01((d - 10.0) / 14.0)
            if y >= 229 and 256 <= x <= 276 and d > 12:
                keep = 1.0
            w *= (1.0 - keep)
            if x < 267 and y < 229 and keep > 0 and o.sum() / 3.0 < 186:
                # foot edge that was darkened by the painting's shadow: relight it
                b = bg(x, y)
                c = b * (1 - 0.6 * keep) + np.array([228.0, 204.0, 190.0]) * 0.6 * keep
                canvas.stroke([(x, y), (x, y)], (int(c[0]), int(c[1]), int(c[2])), width=1, opacity=1)
                continue
            if w <= 0.02:
                continue
        b = bg(x, y)
        n = rs.normal(0, 0.6 if y < 228 else 1.2)
        c = b + n
        c = o * (1 - w) + c * w
        col = (int(max(0, min(255, round(c[0])))), int(max(0, min(255, round(c[1])))), int(max(0, min(255, round(c[2])))))
        canvas.stroke([(x, y), (x, y)], col, width=1, opacity=1)
