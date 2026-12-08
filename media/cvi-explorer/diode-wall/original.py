def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def depth_at(x, y):
    # A subtle, smoothly varying surface texture.
    texture = 1.0 * math.sin(0.035 * x + 0.021 * y)
    texture += 0.55 * math.cos(0.017 * x - 0.030 * y)

    # Receding ceiling plane and its diagonal corner.
    if x <= 242:
        ceiling_edge = 38.0 + 0.20 * x
    else:
        ceiling_edge = 86.0 - 0.67 * (x - 242.0)

    if y < ceiling_edge:
        d = 132.0 + 0.025 * x - 0.07 * y + 0.35 * texture

    # Near wall on the left side of the image.
    elif x < 89:
        d = 207.0 - 0.022 * y + 0.018 * x + texture

        # Hanging picture/tapestry.
        if x < 37 and 147 < y < 337:
            d += 16.0
            if x < 4 or x > 32 or y < 151 or y > 332:
                d -= 4.0

    # Deep hallway and doorway.
    elif x < 132:
        if y >= 190:
            d = 101.0 - 0.012 * (y - 255.0) + 0.025 * (x - 102.0)
            # Door bevels and inset panel edges.
            if 92 < x < 97 or 123 < x < 129:
                d += 12.0
            if 98 < x < 120 and (215 < y < 221 or 353 < y < 360):
                d += 4.0
        else:
            d = 126.0 - 0.07 * (y - 128.0) + 0.08 * (x - 102.0)

        d += 0.65 * texture

        # Small raised door handle.
        q = ((x - 112.0) / 3.3) ** 2 + ((y - 333.0) / 5.0) ** 2
        if q < 1.0:
            d += 24.0 * (1.0 - 0.25 * q)

        # Ceiling fixture in the distant hall.
        q = ((x - 114.0) / 14.0) ** 2 + ((y - 124.0) / 5.5) ** 2
        if q < 1.0:
            d += 13.0 * (1.0 - 0.35 * q)

    # Side wall and door jamb inside the hallway.
    elif x < 175:
        d = 139.0 + 0.055 * (x - 132.0) - 0.055 * (y - 200.0)
        if 135 < x < 140:
            d -= 8.0
        if 151 < x < 155:
            d += 5.0
        d += 0.6 * texture

    # Dark inner return wall and framed artwork.
    elif x < 242:
        d = 157.0 + 0.018 * (x - 175.0) - 0.035 * (y - 200.0)
        d += 0.65 * texture

        if 201 < x < 240 and 192 < y < 296:
            d += 17.0
            if x < 206 or x > 236 or y < 197 or y > 290:
                d += 5.0
            else:
                d += 1.5 * math.sin(0.22 * x + 0.12 * y)

    # Broad foreground wall. Its gentle slope preserves the requested
    # relative ordering across the six locations.
    else:
        d = 210.0 - 0.155 * (x - 256.0) - 0.115 * (y - 128.0)
        d += texture

        # Very subtle raised surface marks on the wall.
        for ox, oy, rx, ry, bump in (
            (337.0, 132.0, 5.0, 7.0, 3.0),
            (354.0, 126.0, 4.0, 6.0, 2.5),
            (345.0, 151.0, 3.0, 5.0, 2.0),
        ):
            q = ((x - ox) / rx) ** 2 + ((y - oy) / ry) ** 2
            if q < 1.0:
                d += bump * (1.0 - q)

    return int(round(clamp(d, 0.0, 255.0)))

# Cover the blank canvas with small, overlapping grayscale strokes.
# The 2-pixel sampling keeps the map dense while staying well below
# the stroke limit.
for y in range(0, H, 2):
    cy = y + 1
    for x in range(0, W, 2):
        cx = x + 1
        value = depth_at(cx, cy)
        color = (value, value, value)
        canvas.stroke([(x, cy), (min(x + 2, W), cy)],
                      color, width=2.2, opacity=1)
