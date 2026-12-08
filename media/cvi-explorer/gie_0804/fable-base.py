# Remove the swan: repaint the swan silhouette (plus its reflection) with
# horizontally interpolated lake water sampled from just outside the mask.

ctrl = [
    (226, 132, 152),
    (234, 127, 154),
    (242, 118, 155),
    (250, 113, 158),
    (256, 120, 160),
    (262, 130, 163),
    (270, 138, 167),
    (280, 143, 170),
    (290, 146, 174),
    (298, 148, 182),
    (304, 150, 210),
    (310, 152, 258),
    (316, 153, 288),
    (324, 156, 301),
    (332, 158, 299),
    (340, 164, 286),
    (348, 172, 268),
    (358, 182, 252),
    (372, 192, 240),
    (386, 198, 232),
]

PAD = 7


def span_at(y):
    if y <= ctrl[0][0]:
        return float(ctrl[0][1]), float(ctrl[0][2])
    if y >= ctrl[-1][0]:
        return float(ctrl[-1][1]), float(ctrl[-1][2])
    for i in range(len(ctrl) - 1):
        y0, a0, b0 = ctrl[i]
        y1, a1, b1 = ctrl[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / float(y1 - y0) if y1 > y0 else 0.0
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return float(ctrl[-1][1]), float(ctrl[-1][2])


def sample(x, y):
    x = int(max(0, min(W - 1, x)))
    y = int(max(0, min(H - 1, y)))
    c = rgb(x, y)
    return (float(c[0]), float(c[1]), float(c[2]))


def side_color(x, y):
    r = 0.0
    g = 0.0
    b = 0.0
    for dy in (-2, 0, 2):
        c = sample(x, y + dy)
        r += c[0]
        g += c[1]
        b += c[2]
    return (r / 3.0, g / 3.0, b / 3.0)


random.seed(7)

# Base inpainting: row-by-row horizontal interpolation with gentle ripple shading.
for y in range(ctrl[0][0], ctrl[-1][0] + 1):
    a, b = span_at(y)
    xs = a - PAD
    xe = b + PAD
    cl = side_color(xs - 5, y)
    cr = side_color(xe + 5, y)
    span = max(1.0, xe - xs)

    x = xs
    while x < xe:
        x2 = min(xe, x + 8.0)
        t = ((x + x2) * 0.5 - xs) / span
        if t < 0.0:
            t = 0.0
        if t > 1.0:
            t = 1.0

        br = cl[0] + (cr[0] - cl[0]) * t
        bg = cl[1] + (cr[1] - cl[1]) * t
        bb = cl[2] + (cr[2] - cl[2]) * t

        # ripple modulation, faded out at the mask edges so seams stay invisible
        edge = math.sin(math.pi * t)
        wave = 0.055 * math.sin(y * 1.63 + t * 4.1) + 0.035 * math.sin(y * 0.41 + 1.2)
        jit = (random.random() - 0.5) * 0.05
        f = 1.0 + (wave + jit) * (0.35 + 0.65 * edge)

        color = (
            int(max(0, min(255, br * f))),
            int(max(0, min(255, bg * f))),
            int(max(0, min(255, bb * f))),
        )
        canvas.stroke([(x, float(y)), (x2, float(y))], color, width=2.4)
        x = x2

# A few soft highlight slivers to restore the water's streaky sheen.
for i in range(46):
    y = random.randint(ctrl[0][0] + 6, ctrl[-1][0] - 6)
    a, b = span_at(y)
    xs = a - PAD * 0.5
    xe = b + PAD * 0.5
    if xe - xs < 14:
        continue
    x1 = random.uniform(xs, xe - 12)
    x2 = min(xe, x1 + random.uniform(10, 34))
    base = side_color(x1 - 4, y)
    lift = 1.10 + random.random() * 0.12
    color = (
        int(max(0, min(255, base[0] * lift))),
        int(max(0, min(255, base[1] * lift))),
        int(max(0, min(255, base[2] * lift))),
    )
    canvas.stroke([(x1, float(y)), (x2, float(y))], color, width=1.6, opacity=0.35)
