# Reconstruct the water and distant shoreline beneath the swan, using
# clean texture from the original photograph at matching heights.
src = np.asarray(input_rgb, dtype=np.float32)
yy, xx = np.mgrid[0:H, 0:W]

def polygon_mask(vertices):
    inside = np.zeros((H, W), dtype=bool)
    previous = vertices[-1]
    for current in vertices:
        x1, y1 = previous
        x2, y2 = current
        if y1 != y2:
            crossing = ((y1 > yy) != (y2 > yy))
            edge_x = x1 + (yy - y1) * (x2 - x1) / float(y2 - y1)
            inside ^= crossing & (xx < edge_x)
        previous = current
    return inside

def expand(mask):
    result = mask.copy()
    result[1:, :] |= mask[:-1, :]
    result[:-1, :] |= mask[1:, :]
    result[:, 1:] |= mask[:, :-1]
    result[:, :-1] |= mask[:, 1:]
    result[1:, 1:] |= mask[:-1, :-1]
    result[:-1, :-1] |= mask[1:, 1:]
    result[1:, :-1] |= mask[:-1, 1:]
    result[:-1, 1:] |= mask[1:, :-1]
    return result

bird = polygon_mask([
    (119, 264), (125, 255), (131, 249), (133, 243),
    (140, 239), (149, 237), (159, 241), (165, 248),
    (168, 257), (167, 276), (165, 296), (163, 315),
    (162, 330), (167, 338), (174, 326), (184, 315),
    (199, 307), (215, 301), (232, 297), (249, 299),
    (265, 304), (279, 311), (290, 311), (303, 307),
    (299, 317), (290, 323), (282, 330), (273, 336),
    (254, 342), (233, 345), (208, 347), (184, 348),
    (164, 348), (151, 346), (145, 340), (144, 329),
    (147, 308), (149, 288), (152, 270), (151, 260),
    (147, 258), (140, 262), (130, 266), (121, 268)
])

reflection = polygon_mask([
    (146, 342), (172, 341), (200, 342), (236, 341),
    (268, 338), (284, 340), (289, 347), (279, 355),
    (260, 362), (236, 367), (210, 370), (186, 372),
    (173, 378), (170, 386), (175, 392), (168, 400),
    (169, 407), (176, 414), (169, 422), (164, 431),
    (154, 436), (138, 434), (136, 428), (149, 422),
    (145, 415), (151, 408), (148, 400), (151, 393),
    (149, 384), (153, 376), (147, 367), (149, 359),
    (144, 352)
])

removed = bird | reflection
alpha = removed.astype(np.float32)
grown = removed.copy()
for strength in (1.0, 1.0, 0.85, 0.55, 0.25):
    grown = expand(grown)
    alpha = np.maximum(alpha, grown.astype(np.float32) * strength)
domain = expand(grown)

ys, xs = np.nonzero(domain)
left = max(0, int(xs.min()) - 2)
right = min(W, int(xs.max()) + 3)
top = max(0, int(ys.min()) - 2)
bottom = min(H, int(ys.max()) + 3)

px = xx[top:bottom, left:right].astype(np.float32)
py = yy[top:bottom, left:right]

# Keep the shoreline at its original height. Below it, borrow uninterrupted
# ripples from the clean left-hand water rather than from the bird's wake.
shore_x = px + 61.0
water_x = 5.0 + 0.79 * (px - 142.0)
transition = np.clip((py - 282.0) / 10.0, 0.0, 1.0)
donor_x = shore_x * (1.0 - transition) + water_x * transition

deep_transition = np.clip((py - 380.0) / 24.0, 0.0, 1.0)
donor_x = donor_x * (1.0 - deep_transition) + (px - 85.0) * deep_transition
donor_x = np.clip(donor_x, 0.0, W - 1.001)

ix = np.floor(donor_x).astype(np.int32)
fraction = (donor_x - ix)[..., None]
texture = (
    src[py, ix] * (1.0 - fraction)
    + src[py, ix + 1] * fraction
)
contrast = (1.0 - 0.10 * transition)[..., None]
texture = texture * contrast

original = src[top:bottom, left:right]
active = domain[top:bottom, left:right]
boundary_correction = original - texture
correction = boundary_correction.copy()
correction[active] = 0.0
interior = active[1:-1, 1:-1, None]

# Harmonic boundary correction retains the borrowed ripple detail while
# matching the surrounding water's lighting without a visible patch edge.
for iteration in range(1500):
    average = 0.25 * (
        correction[:-2, 1:-1]
        + correction[2:, 1:-1]
        + correction[1:-1, :-2]
        + correction[1:-1, 2:]
    )
    correction[1:-1, 1:-1] = np.where(
        interior, average, boundary_correction[1:-1, 1:-1]
    )

reconstructed = np.clip(texture + correction, 0.0, 255.0)
weight = alpha[top:bottom, left:right, None]
result = np.clip(
    reconstructed * weight + original * (1.0 - weight),
    0.0, 255.0
)
result = np.rint(result).astype(np.uint8)

for local_y in range(bottom - top):
    positions = np.flatnonzero(weight[local_y, :, 0] > 0.0)
    for local_x in positions:
        color = result[local_y, local_x]
        x = left + int(local_x)
        y = top + local_y
        canvas.stroke(
            [(x, y), (x, y)],
            (int(color[0]), int(color[1]), int(color[2])),
            width=1,
            opacity=1
        )
