def avg(y0, y1, x0, x1):
    patch = input_rgb[y0:y1, x0:x1, :].reshape(-1, 3)
    m = patch.mean(axis=0)
    return (float(m[0]), float(m[1]), float(m[2]))

XL, XR = 261, 385
seg = 6
xs = list(range(XL, XR + 1, seg))
if xs[-1] != XR:
    xs.append(XR)

# Fill the wall where the painting was, row by row, blending left/right wall samples
for y in range(66, 230):
    ya = max(0, y - 1)
    yb = min(H, y + 2)
    cl = avg(ya, yb, 250, 258)
    cr = avg(ya, yb, 388, 396)
    for i in range(len(xs) - 1):
        xa = xs[i]
        xb = xs[i + 1]
        t = ((xa + xb) / 2.0 - XL) / float(XR - XL)
        col = (
            int(round(cl[0] * (1 - t) + cr[0] * t)),
            int(round(cl[1] * (1 - t) + cr[1] * t)),
            int(round(cl[2] * (1 - t) + cr[2] * t)),
        )
        canvas.stroke([(xa - 1, y), (xb + 1, y)], col, width=2.6, opacity=1)

# Restore the platform's back strip where the painting's bottom edge sat
for x in range(XL, XR + 1):
    c = avg(236, 240, x, x + 1)
    col = (int(round(c[0])), int(round(c[1])), int(round(c[2])))
    canvas.stroke([(x, 229), (x, 234)], col, width=1.6, opacity=1)
