# Reconstruct the wall and the narrow strip of floor hidden by the painting.
src = input_rgb.astype(float)
random.seed(19)

def wall_terms(x, y):
    u = (x - 320.0) / 180.0
    v = (y - 145.0) / 180.0
    return [1.0, u, v, u * u, u * v, v * v]

samples = []
colors = []

# Unobstructed wall surrounding the canvas and its cast shadow.
for y in range(36, 65, 3):
    for x in range(239, 435, 3):
        samples.append(wall_terms(x, y))
        colors.append(src[y, x])

for y in range(65, 221, 3):
    for x in range(241, 257, 3):
        samples.append(wall_terms(x, y))
        colors.append(src[y, x])
    for x in range(389, 435, 3):
        samples.append(wall_terms(x, y))
        colors.append(src[y, x])

a = np.array(samples, dtype=float)
b = np.array(colors, dtype=float)
keep = np.ones(len(samples), dtype=bool)

# Reject any foreground or shadow pixels entering the sampling strips.
for iteration in range(4):
    coefficients = np.linalg.lstsq(a[keep], b[keep], rcond=None)[0]
    residual = np.sqrt(np.mean((a @ coefficients - b) ** 2, axis=1))
    scale = float(np.median(residual[keep]))
    keep = residual < max(2.4, 3.5 * scale)

def wall_color(x, y):
    return np.array(wall_terms(x, y)) @ coefficients

# Preserve the existing wall/floor junction's height, color, and fine shadow.
junction = {}
for y in range(223, 240):
    junction[y] = np.mean(src[y, 395:430], axis=0)

floor_x = []
floor_rgb = []
for y in range(241, 247):
    for x in range(310, 435, 4):
        floor_x.append([1.0, (x - 412.0) / 100.0, y - 244.0])
        floor_rgb.append(src[y, x])
floor_fit = np.linalg.lstsq(
    np.array(floor_x, dtype=float),
    np.array(floor_rgb, dtype=float),
    rcond=None
)[0]
floor_slope = np.clip(floor_fit[1] / 100.0, -0.12, 0.12)

def clamp01(value):
    return max(0.0, min(1.0, value))

for y in range(67, 240):
    for x in range(257, 387):
        # Feather outside the object, leaving its frame and shadow fully covered.
        alpha = min(
            clamp01((x - 257.0) / 4.0),
            clamp01((386.0 - x) / 5.0),
            clamp01((y - 67.0) / 3.0),
            clamp01((239.0 - y) / 4.0)
        )
        if alpha <= 0.0:
            continue

        original = src[y, x]

        # The woman's foot overlaps the lower-left corner of the painting.
        # Keep its original skin pixels and antialiased outline untouched.
        if y >= 223 and x <= 280:
            warm = original[0] - original[2]
            red_green = original[0] - original[1]
            if warm > 8.0 and red_green > 2.0:
                continue
            if y >= 232 and x <= 276:
                continue

        replacement = wall_color(x, y)

        if y >= 223:
            wall_delta = wall_color(x, y) - wall_color(412.0, y)
            floor_delta = (x - 412.0) * floor_slope
            floor_weight = clamp01((y - 228.0) / 3.0)
            delta = (
                wall_delta * (1.0 - floor_weight)
                + floor_delta * floor_weight
            )
            matched_row = junction[y] + delta
            junction_weight = clamp01((y - 223.0) / 3.0)
            replacement = (
                replacement * (1.0 - junction_weight)
                + matched_row * junction_weight
            )

        # Reuse only high-frequency texture from an untouched nearby surface.
        tx = 394 + ((x - 257) % 34)
        local_mean = np.mean(src[y - 1:y + 2, tx - 1:tx + 2], axis=(0, 1))
        texture = src[y, tx] - local_mean
        replacement = replacement + 0.65 * texture

        result = original * (1.0 - alpha) + replacement * alpha
        color = tuple(int(round(float(c))) for c in np.clip(result, 0, 255))
        canvas.stroke([(x, y), (x, y)], color, width=1)
