# Remove swan: fill masked regions with background/water texture sampled from same rows elsewhere
def inside(poly, X, Y):
    res = np.zeros(X.shape, dtype=bool)
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / ((yj - yi) + 1e-9) + xi)
        res ^= cond
        j = i
    return res

YY, XX = np.mgrid[0:H, 0:W]
neck = [(117,262),(122,251),(132,240),(148,237),(161,243),(167,257),(168,290),(168,320),(172,342),(150,343),(144,320),(146,282),(141,264),(130,267)]
body = [(160,335),(172,318),(190,304),(215,297),(245,297),(272,301),(287,311),(303,310),(292,322),(276,332),(256,339),(222,343),(186,344),(165,344)]
refl = [(143,342),(166,342),(170,362),(167,392),(162,416),(152,437),(139,433),(146,402),(147,372)]

m_top = inside(neck, XX, Y=YY)
blob = [(218,282),(252,282),(252,299),(218,299)]
m_body = inside(body, XX, YY) | inside(refl, XX, YY) | inside(blob, XX, YY)
mask = m_top | m_body

# dilate by 3 px
d = np.zeros_like(mask)
for dy in range(-3, 4):
    for dx in range(-3, 4):
        d |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
mask = d

src = input_rgb.astype(np.float32)
mf = mask.astype(np.float32)
k = 4
pad = np.pad(mf, k, mode='edge')
bl = np.zeros_like(mf)
for dy in range(-k, k + 1):
    for dx in range(-k, k + 1):
        bl += pad[k + dy:k + dy + H, k + dx:k + dx + W]
bl /= (2 * k + 1) ** 2
alpha = np.where(mask, 1.0, bl)

shift = np.where(YY < 262, 65, 80)
fillH = src[YY, np.clip(XX - shift, 0, W - 1)]

rows = np.arange(H)
ref = src[:, 320:400].mean(axis=1)
g = ref[rows] / (ref[np.clip(rows + 52, 0, H - 1)] + 1e-3)
g = np.clip(g, 0.8, 1.8)
yv = np.clip(YY + 52, 0, H - 1)
uu = (XX - 165) % 180
uu = np.where(uu > 90, 180 - uu, uu)
fillV = src[YY, np.clip(315 + uu, 0, W - 1)]

wt = np.clip((XX - 164) / 16.0, 0, 1)
wt = np.where(YY < 262, 0, wt)
fill = fillH * (1 - wt[:, :, None]) + fillV * wt[:, :, None]
fill = np.clip(fill, 0, 255)

ys, xs = np.nonzero(alpha > 0.03)
for y, x in zip(ys.tolist(), xs.tolist()):
    c = fill[y, x]
    canvas.stroke([(x, y), (x, y)], (int(c[0]), int(c[1]), int(c[2])), width=1.2, opacity=float(min(1.0, alpha[y, x])))
