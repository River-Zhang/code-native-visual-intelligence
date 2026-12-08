random.seed(23)

def smoothstep(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)

left_colors = []
right_colors = []
for row in range(H):
    low = max(0, min(row, 223) - 4)
    high = min(224, min(row, 223) + 5)
    left_colors.append(np.mean(input_rgb[low:high, 239:245], axis=(0, 1)))
    right_colors.append(np.mean(input_rgb[low:high, 390:401], axis=(0, 1)))

for row in range(62, 239):
    for column in range(240, 392):
        strength = smoothstep((column - 240) / 10.0)
        strength *= smoothstep((392 - column) / 10.0)
        strength *= smoothstep((row - 62) / 8.0)
        original = np.array(rgb(column, row), dtype=float)
        if row >= 223 and column < 280:
            warmth = original[0] - original[2]
            if warmth > 9:
                continue
        blend = (column - 242.0) / 153.0
        wall = left_colors[row] * (1.0 - blend) + right_colors[row] * blend
        wall += random.gauss(0, 0.38)
        seam = 228.7 - (column - 240) / 145.0
        distance = row - seam
        floor = np.mean(input_rgb[238:243, column], axis=0)
        if distance < -1.6:
            color = wall
        elif distance < -0.65:
            color = wall - 1.8
        elif distance < 0.25:
            fraction = smoothstep((distance + 0.65) / 0.9)
            color = wall * (1.0 - fraction) + np.array([59, 64, 67]) * fraction
        elif distance < 1.1:
            color = np.array([53, 58, 61], dtype=float)
        elif distance < 3.7:
            fraction = 1.0 - math.exp(-(distance - 1.1) * 1.6)
            color = np.array([76, 81, 83]) * (1.0 - fraction) + floor * fraction
        else:
            color = floor + random.gauss(0, 0.65)
        if row >= 234:
            strength *= smoothstep((239 - row) / 5.0)
        color = np.clip(color, 0, 255)
        canvas.stroke([(column, row), (column, row)], tuple(color), width=1, opacity=strength)
