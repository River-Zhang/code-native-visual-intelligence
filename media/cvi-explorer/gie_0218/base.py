# Turn only the existing green arrow, preserving the rest of the sign.
rng = random.Random(23)

def basis(x, y):
    u = (x - 294.0) / 45.0
    v = (y - 169.0) / 37.0
    return np.array([1.0, u, v, u * v, u * u, v * v])

# Estimate the gently varying yellow paint behind the arrow.
samples = []
colors = []
for y in range(135, 198):
    for x in range(251, 339):
        c = input_rgb[y, x].astype(float)
        if c[0] > 190 and c[1] > 155 and c[0] - c[1] > 12:
            samples.append(basis(x, y))
            colors.append(c)

design = np.array(samples)
observed = np.array(colors)
keep = np.ones(len(colors), dtype=bool)
for iteration in range(4):
    coefficients = np.linalg.lstsq(
        design[keep], observed[keep], rcond=None
    )[0]
    residuals = observed - design @ coefficients
    keep = np.max(np.abs(residuals), axis=1) < 5.0

paper_noise = residuals[keep]
paper_noise = paper_noise - np.mean(paper_noise, axis=0)

def background(x, y):
    return basis(x, y) @ coefficients

def paint_pixel(x, y, color):
    c = tuple(int(round(float(t))) for t in np.clip(color, 0, 255))
    canvas.stroke([(x, y), (x, y)], c, width=1)

# Isolate the arrow by its ink color, including its antialiased boundary.
x0, y0 = 260, 138
patch = input_rgb[y0:198, x0:331].astype(float)
green = (
    (patch[:, :, 1] > patch[:, :, 0] * 1.02)
    & (patch[:, :, 1] > patch[:, :, 2] * 1.15)
)
ink_color = np.median(patch[green], axis=0)
mask = green.copy()

for iteration in range(2):
    padded = np.pad(mask, 1, mode="constant")
    expanded = np.zeros_like(mask)
    for dy in range(3):
        for dx in range(3):
            expanded |= padded[
                dy:dy + mask.shape[0],
                dx:dx + mask.shape[1]
            ]
    mask = expanded

positions = np.argwhere(mask)

# Restore the paper where the upward arrow originally stood.
for py, px in positions:
    x, y = x0 + int(px), y0 + int(py)
    noise = paper_noise[rng.randrange(len(paper_noise))]
    paint_pixel(x, y, background(x, y) + noise)

# Rotate the actual arrow pixels 90 degrees counterclockwise.
# Correct only the paper contribution at its antialiased edges.
for py, px in positions:
    x, y = x0 + int(px), y0 + int(py)
    nx = 294 + (y - 169)
    ny = 169 - (x - 294)

    original = input_rgb[y, x].astype(float)
    old_paper = background(x, y)
    new_paper = background(nx, ny)
    ink_difference = old_paper - ink_color
    denominator = float(np.dot(ink_difference, ink_difference))
    coverage = float(np.dot(old_paper - original, ink_difference))
    coverage = max(0.0, min(1.0, coverage / max(denominator, 1.0)))

    rotated_color = original + (1.0 - coverage) * (new_paper - old_paper)
    paint_pixel(nx, ny, rotated_color)
