# A spray-painted, retro rocket mural on a weathered brick wall.
random.seed(23)

def col(c):
    return tuple(max(0, min(255, int(v))) for v in c)

def line(p, c, w=1, a=1, clip=None):
    canvas.stroke(p, col(c), width=w, opacity=a, clip=clip)

def dot(x, y, r, c, a=1, clip=None):
    line([(x, y), (x + 0.01, y + 0.01)], c, max(0.2, r * 2), a, clip)

def poly(p, c, a=1):
    canvas.polygon(p, col(c), opacity=a)

def curve(start, segments, n=18):
    out = [start]
    p0 = start
    for p1, p2, p3 in segments:
        for j in range(1, n + 1):
            t = j / n
            u = 1 - t
            out.append((
                u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0],
                u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]
            ))
        p0 = p3
    return out

def outlined(p, fill, edge=(12, 24, 35), width=8, opacity=1):
    poly(p, fill, opacity)
    line(p + [p[0]], edge, width)

# Mortar, including subtle changes in illumination across the wall.
for y in range(0, H, 3):
    q = 1 - abs(y - 440) / 1000
    line([(0, y), (W, y)], (52 + 12*q, 48 + 11*q, 43 + 8*q), 3.2)

bricks = []
courses = []
y0 = -23
row = 0
while y0 < H:
    bh = random.choice([75, 78, 80, 82])
    courses.append(y0)
    x0 = -random.uniform(95, 200) if row % 2 else -random.uniform(5, 70)
    while x0 < W:
        bw = random.uniform(177, 223)
        xa, xb = x0 + 4, x0 + bw - 4
        ya, yb = y0 + 4, y0 + bh - 4
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        light = max(0, 1 - (((mx-510)/810)**2 + ((my-420)/1050)**2))
        warm = random.uniform(-14, 14)
        base = col((86 + 37*light + warm,
                    46 + 23*light + warm*0.55,
                    36 + 17*light + warm*0.32))
        pts = [
            (xa + random.uniform(-1, 1), ya + 1),
            (xb - 1, ya + random.uniform(-1.2, 1.2)),
            (xb + random.uniform(-1, 1), yb - 1),
            (xa + 1, yb + random.uniform(-1, 1))
        ]
        poly(pts, base)
        line([(xa+1, ya+2), (xb-2, ya+1)], tuple(v+26 for v in base), 2.2, 0.48)
        line([(xa+1, ya+3), (xa+1, yb-2)], tuple(v+17 for v in base), 1.5, 0.42)
        line([(xa+2, yb), (xb, yb), (xb, ya+3)], (36, 29, 26), 3, 0.64)

        # Pressed clay striations, worn faces, pores and little chips.
        for k in range(17):
            yy = random.uniform(ya+5, yb-5)
            xx = random.uniform(xa+3, xb-12)
            length = min(random.uniform(12, 76), xb-xx-2)
            change = random.uniform(-19, 20)
            cc = (base[0]+change, base[1]+change*.83, base[2]+change*.65)
            line([(xx, yy), (xx+length*.55, yy+random.uniform(-1, 1)),
                  (xx+length, yy+random.uniform(-1.2, 1.2))],
                 cc, random.uniform(1.1, 4.6), random.uniform(.22, .55))
        for k in range(125):
            xx, yy = random.uniform(xa+3, xb-3), random.uniform(ya+3, yb-3)
            change = random.choice([-1, -1, 1]) * random.uniform(9, 40)
            cc = (base[0]+change, base[1]+change*.85, base[2]+change*.65)
            length = random.uniform(.3, 4.7)
            line([(xx, yy), (xx+length, yy+random.uniform(-.8, .8))],
                 cc, random.uniform(.55, 1.65), random.uniform(.2, .6))
        if random.random() < .58:
            xx = random.uniform(xa+12, xb-22)
            yy = random.uniform(ya+8, yb-20)
            line([(xx, yy), (xx+5, yy+5), (xx+3, yy+10),
                  (xx+9, yy+16)], (45, 31, 28), .8, .5)
        bricks.append((xa, xb, ya, yb, base))
        x0 += bw
    y0 += bh
    row += 1

for yy in courses:
    for k in range(75):
        x = random.uniform(0, W)
        dot(x, yy + random.uniform(-2.5, 2.5),
            random.uniform(.4, 1), (129, 113, 91), random.uniform(.16, .4))

# Traces of old weathering at the exposed edges.
for k in range(55):
    x = random.choice([random.uniform(0, 155), random.uniform(885, 1024)])
    y = random.uniform(-30, 1000)
    line([(x, y), (x+random.uniform(-3, 3), y+random.uniform(20, 110))],
         (29, 29, 27), random.uniform(1, 5), random.uniform(.06, .17))

ink = (10, 23, 36)
cloud = curve((254, 677), [
    ((168, 691), (149, 623), (187, 578)),
    ((112, 551), (122, 472), (186, 440)),
    ((145, 375), (188, 315), (256, 327)),
    ((241, 252), (308, 207), (366, 246)),
    ((407, 177), (489, 184), (520, 237)),
    ((590, 175), (677, 191), (686, 257)),
    ((758, 222), (827, 272), (797, 331)),
    ((871, 347), (884, 425), (830, 466)),
    ((880, 526), (845, 590), (791, 589)),
    ((830, 667), (762, 727), (696, 694)),
    ((659, 781), (579, 773), (547, 729)),
    ((475, 798), (400, 774), (397, 728)),
    ((330, 776), (257, 739), (254, 677))
], 15)

# Diffuse aerosol beyond the painted silhouette.
line(cloud + [cloud[0]], (15, 108, 113), 61, .055)
line(cloud + [cloud[0]], (22, 142, 142), 35, .075)
for k in range(1600):
    px, py = random.choice(cloud)
    x = px + random.gauss(0, 20)
    y = py + random.gauss(0, 20)
    cc = random.choice([(17, 137, 139), (30, 55, 77), (111, 45, 112), (46, 173, 165)])
    dot(x, y, random.uniform(.35, 2.5), cc, random.uniform(.1, .45))

# Gravity-driven drips are vertical, independent of the rocket's angle.
for x, y, length, color in [
    (232, 620, 132, (34, 166, 160)),
    (266, 682, 137, (22, 131, 138)),
    (287, 693, 75, (69, 190, 171)),
    (352, 725, 109, (55, 85, 128)),
    (713, 690, 101, (91, 53, 125)),
    (746, 660, 116, (51, 143, 148)),
    (791, 556, 115, (33, 151, 151)),
    (566, 735, 77, (114, 51, 129))
]:
    pts = [(x, y), (x+.8, y+length*.6), (x-1, y+length)]
    line(pts, ink, 10, .7)
    line(pts, color, 6, .9)
    dot(x-1, y+length, 3.8, color, .95)
    line([(x-1.7, y+16), (x-1.2, y+length-8)], (111, 219, 192), 1.1, .35)

poly([(x+8, y+13) for x, y in cloud], (47, 25, 65), .9)
poly(cloud, (15, 91, 99), .91)
line(cloud + [cloud[0]], ink, 12, .9)
cloud_clip = canvas.clip("painted_cosmic_cloud", cloud)

for x, y, radius, color, alpha in [
    (294, 389, 145, (22, 165, 159), .64),
    (380, 577, 150, (28, 141, 148), .5),
    (650, 340, 132, (33, 120, 139), .5),
    (730, 508, 140, (19, 109, 127), .5),
    (535, 706, 147, (99, 48, 132), .66),
    (268, 642, 93, (51, 89, 142), .57),
    (696, 670, 108, (87, 44, 119), .5)
]:
    dot(x, y, radius, color, alpha, cloud_clip)

for k in range(95):
    x, y = random.uniform(140, 865), random.uniform(220, 780)
    line([(x-25, y+29), (x+random.uniform(15, 70), y-random.uniform(16, 65))],
         random.choice([(45, 179, 168), (18, 75, 99), (72, 75, 130)]),
         random.uniform(4, 19), random.uniform(.04, .16), cloud_clip)

for a, b in [(12, 46), (65, 99), (112, 146), (163, 191)]:
    line(cloud[a:b], (73, 204, 185), 4.5, .64)
    line([(x-3, y-3) for x, y in cloud[a:b]], (91, 220, 192), 1.3, .55)

# A loose, broken orbital swoosh behind the ship.
def orbit(t0, t1, rx=353, ry=188):
    p = []
    ang = -.52
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(100):
        t = t0 + (t1-t0)*i/99
        xx, yy = rx*math.cos(t), ry*math.sin(t)
        p.append((512+xx*ca-yy*sa, 482+xx*sa+yy*ca))
    return p

for a, b in [(.12, 1.36), (1.68, 3.13), (3.40, 5.82)]:
    pp = orbit(a, b)
    line(pp, (30, 26, 57), 20, .86)
    line(pp, (222, 60, 134), 10, .95)
    line([(x-2, y-2) for x, y in pp], (255, 132, 159), 2.4, .8)
line(orbit(3.66, 4.37, 369, 204), (111, 232, 207), 5, .85)
line(orbit(.38, .94, 367, 203), (255, 188, 63), 5.5, .9)

# Paint splashes and hand-drawn cosmic symbols.
for k in range(110):
    x, y = random.choice(cloud)
    x += random.gauss(0, 25)
    y += random.gauss(0, 25)
    dot(x, y, random.uniform(1, 3.4),
        random.choice([(249, 98, 148), (90, 228, 204), (245, 188, 67)]),
        random.uniform(.4, .9))

def star(cx, cy, r, color, count=4, turn=-math.pi/2):
    p = []
    for i in range(count*2):
        a = turn + i*math.pi/count
        rr = r if i % 2 == 0 else r*(.28 if count == 4 else .46)
        p.append((cx+math.cos(a)*rr, cy+math.sin(a)*rr))
    poly([(x+4, y+5) for x, y in p], (49, 30, 66), .8)
    outlined(p, color, ink, 5.5)
    line([(cx-r*.12, cy-r*.56), (cx-r*.04, cy-r*.11),
          (cx+r*.43, cy-r*.02)], (255, 248, 185), 2.4, .9)

star(306, 282, 32, (255, 199, 61), 5, -.28)
star(216, 487, 28, (159, 244, 218))
star(776, 285, 38, (255, 209, 66))
star(779, 611, 31, (255, 183, 64), 5, -.4)
star(628, 792, 25, (166, 238, 207))
star(433, 191, 16, (255, 225, 113))
star(858, 463, 18, (251, 205, 87))
for x, y, r in [(250, 367, 6), (360, 207, 5), (741, 435, 6),
                 (691, 737, 5), (197, 600, 4), (822, 377, 4),
                 (358, 689, 4), (541, 810, 4)]:
    line([(x-r, y), (x+r, y)], (178, 240, 212), 2.5, .9)
    line([(x, y-r), (x, y+r)], (178, 240, 212), 2.5, .9)

# Rocket coordinates: its pointed bow leans toward the upper right.
theta = .40
ct, st = math.cos(theta), math.sin(theta)
def T(p):
    x, y = p
    return (555 + x*ct - y*st, 439 + x*st + y*ct)

def TP(p):
    return [T(q) for q in p]

def rline(p, c, w=1, a=1, clip=None):
    line(TP(p), c, w, a, clip)

def rpoly(p, c, a=1):
    poly(TP(p), c, a)

def rshape(p, c, edge=ink, width=9):
    outlined(TP(p), c, edge, width)

def oval(x, y, rx, ry, n=90):
    return [(x+rx*math.cos(2*math.pi*i/n),
             y+ry*math.sin(2*math.pi*i/n)) for i in range(n)]

# Warm aerosol around the exhaust, distinct from the cool space cloud.
for k in range(650):
    yy = random.uniform(258, 492)
    xx = random.gauss(0, 31 + (yy-258)*.09)
    x, y = T((xx, yy))
    dot(x+random.gauss(0, 16), y+random.gauss(0, 11),
        random.uniform(.5, 3.7),
        random.choice([(244, 93, 35), (255, 170, 45), (213, 52, 56)]),
        random.uniform(.08, .38))

flame = curve((-52, 226), [
    ((-80, 254), (-94, 292), (-69, 318)),
    ((-80, 334), (-95, 353), (-99, 370)),
    ((-77, 363), (-67, 355), (-60, 348)),
    ((-73, 378), (-76, 399), (-72, 418)),
    ((-52, 406), (-33, 389), (-24, 381)),
    ((-25, 431), (-9, 469), (-15, 503)),
    ((5, 485), (23, 451), (31, 411)),
    ((43, 417), (56, 425), (65, 435)),
    ((67, 402), (61, 371), (57, 350)),
    ((68, 355), (85, 362), (94, 366)),
    ((92, 329), (72, 289), (55, 229)),
    ((20, 217), (-25, 218), (-52, 226))
], 12)
rline(flame + [flame[0]], (255, 115, 31), 40, .10)
rshape(flame, (245, 82, 38), (32, 27, 38), 11)
inner_flame = curve((-38, 239), [
    ((-51, 270), (-67, 292), (-43, 322)),
    ((-56, 345), (-60, 361), (-61, 379)),
    ((-42, 363), (-29, 350), (-19, 341)),
    ((-23, 391), (-6, 439), (-9, 465)),
    ((12, 426), (16, 392), (16, 367)),
    ((28, 375), (39, 387), (43, 400)),
    ((41, 357), (33, 334), (35, 317)),
    ((47, 326), (55, 331), (61, 339)),
    ((55, 306), (43, 267), (36, 239)),
    ((13, 231), (-17, 231), (-38, 239))
], 12)
rpoly(inner_flame, (255, 192, 41))
core_flame = curve((-24, 237), [
    ((-35, 260), (-39, 284), (-22, 310)),
    ((-28, 327), (-32, 343), (-31, 354)),
    ((-17, 345), (-7, 329), (-4, 324)),
    ((-6, 355), (1, 377), (3, 391)),
    ((21, 351), (23, 329), (17, 308)),
    ((34, 285), (28, 260), (24, 239)),
    ((11, 231), (-13, 231), (-24, 237))
], 12)
rpoly(core_flame, (255, 244, 155))
rline([(-15, 252), (-13, 280), (-8, 294)], (255, 255, 222), 10, .9)
rline([(-69, 335), (-82, 355)], (255, 164, 47), 4)
rline([(39, 371), (51, 408)], (255, 221, 87), 4)
for p, q, w in [
    ((-117, 326), (-129, 369), 6),
    ((-98, 416), (-104, 437), 5),
    ((84, 389), (89, 416), 6),
    ((24, 475), (20, 494), 4),
    ((-45, 464), (-45, 477), 3)
]:
    rline([p, q], ink, w+4, .85)
    rline([p, q], (255, 181, 48), w)

# Swept-back fins, deliberately bold and graphic.
left_fin = curve((-87, 26), [
    ((-131, 54), (-174, 130), (-198, 242)),
    ((-166, 232), (-122, 212), (-83, 201)),
    ((-75, 166), (-58, 139), (-61, 111)),
    ((-67, 79), (-81, 42), (-87, 26))
], 16)
right_fin = curve((86, 28), [
    ((133, 57), (175, 143), (194, 255)),
    ((157, 237), (116, 216), (80, 201)),
    ((73, 172), (58, 141), (62, 110)),
    ((68, 78), (80, 43), (86, 28))
], 16)
for fin in [left_fin, right_fin]:
    rline(fin + [fin[0]], (96, 224, 197), 21, .8)
    rshape(fin, (224, 54, 110), ink, 11)
rpoly([(-93, 53), (-141, 122), (-183, 219), (-142, 184), (-109, 119)],
      (255, 111, 126))
rpoly([(-182, 224), (-94, 193), (-68, 133), (-111, 177)], (145, 32, 89))
rpoly([(92, 57), (142, 137), (177, 228), (132, 183), (104, 109)],
      (252, 101, 119))
rpoly([(91, 162), (135, 203), (181, 239), (86, 197)], (151, 35, 93))
rline([(-102, 71), (-145, 144), (-177, 215)], (255, 179, 153), 4.5)
rline([(111, 98), (147, 160), (170, 211)], (255, 174, 151), 4)
rline([(-184, 226), (-131, 201), (-96, 190)], ink, 3.5)
rline([(108, 192), (169, 230)], ink, 3.5)

# The engine bell sits behind the fuselage and front fin.
nozzle = [(-60, 196), (60, 196), (65, 244), (44, 257),
          (-44, 257), (-65, 244)]
rshape(nozzle, (45, 77, 91), ink, 10)
rpoly([(-48, 213), (-24, 215), (-26, 248), (-48, 243)], (109, 183, 182))
rpoly([(19, 213), (42, 212), (49, 243), (27, 248)], (80, 143, 156))
rline([(-58, 242), (-35, 249), (35, 249), (58, 242)], (12, 28, 40), 6)
rline([(-51, 213), (51, 213)], (204, 232, 206), 5)

body = curve((0, -306), [
    ((58, -253), (97, -185), (103, -112)),
    ((113, -16), (105, 123), (78, 202)),
    ((36, 220), (-36, 220), (-78, 202)),
    ((-105, 123), (-113, -16), (-103, -112)),
    ((-97, -185), (-58, -253), (0, -306))
], 24)
body_world = TP(body)
body_clip = canvas.clip("rocket_fuselage", body_world)
line([(x+5, y+7) for x, y in body_world] +
     [(body_world[0][0]+5, body_world[0][1]+7)],
     (12, 28, 42), 23, .78)
poly(body_world, (244, 237, 201))

# Broad flat-brush highlights and cool cylindrical shading.
rline([(56, -193), (72, -90), (73, 47), (58, 167), (43, 210)],
      (140, 218, 199), 60, 1, body_clip)
rline([(94, -151), (105, -49), (100, 73), (76, 195)],
      (40, 158, 162), 23, .95, body_clip)
rline([(-91, -126), (-96, -12), (-89, 111), (-69, 195)],
      (196, 202, 173), 13, .9, body_clip)
rline([(-49, -142), (-57, -37), (-53, 63), (-41, 122)],
      (255, 253, 223), 24, .87, body_clip)
rline([(50, -120), (61, -11), (59, 74)], (192, 237, 210), 5, .7)

nose = curve((0, -306), [
    ((48, -263), (80, -211), (95, -157)),
    ((43, -143), (-43, -143), (-95, -157)),
    ((-80, -211), (-48, -263), (0, -306))
], 22)
nose_clip = canvas.clip("red_nose_cone", TP(nose))
rpoly(nose, (236, 65, 79))
rline([(39, -267), (68, -212), (82, -160)],
      (165, 32, 78), 35, .85, nose_clip)
rline([(-10, -281), (-40, -236), (-61, -184)],
      (255, 125, 104), 24, .96, nose_clip)
rline([(-12, -280), (-35, -243), (-47, -214)],
      (255, 207, 155), 7, .95, nose_clip)
nose_seam = curve((-95, -157), [
    ((-48, -143), (45, -143), (95, -157))
], 40)
rline(nose_seam, ink, 8)
rline(curve((-85, -145), [((-37, -133), (40, -133), (84, -145))], 30),
      (255, 252, 218), 4, .9)

band = curve((-90, 157), [
    ((-30, 174), (30, 174), (90, 157)),
    ((87, 178), (82, 193), (78, 202)),
    ((35, 220), (-36, 220), (-78, 202)),
    ((-83, 186), (-87, 172), (-90, 157))
], 15)
rpoly(band, (47, 172, 170))
rline(curve((-90, 157), [((-30, 174), (30, 174), (90, 157))], 30), ink, 5.5)
rline(curve((-80, 175), [((-35, 188), (30, 188), (80, 175))], 30),
      (139, 232, 204), 5, .85)
rpoly([(57, 174), (86, 164), (78, 202), (49, 212)], (28, 112, 132))
line(body_world + [body_world[0]], ink, 11)
rline(curve((-7, -296), [
    ((-57, -245), (-88, -184), (-94, -119)),
    ((-102, -35), (-97, 46), (-90, 88))
], 20), (255, 247, 207), 3.3, .9)

# A substantial riveted porthole, with painted glass reflections.
rpoly(oval(0, -60, 61, 65), ink)
rpoly(oval(0, -60, 55, 59), (92, 185, 183))
rpoly(oval(-1, -62, 49, 53), (246, 221, 151))
rpoly(oval(0, -60, 43, 47), (9, 39, 67))
glass_clip = canvas.clip("porthole_glass", TP(oval(0, -60, 42, 46)))
for yy in range(-105, -14, 3):
    t = (yy+105)/91
    rline([(-48, yy), (48, yy)],
          (13+13*t, 49+93*t, 81+99*t), 3.5, 1, glass_clip)
rline([(-29, -31), (10, -88)], (55, 195, 210), 18, .55, glass_clip)
rline([(-25, -63), (-8, -88), (12, -89)], (210, 252, 238), 8, .95, glass_clip)
rline([(-27, -53), (-20, -64)], (240, 255, 240), 4.5, .95, glass_clip)
rline([(17, -26), (30, -35), (35, -49)], (103, 229, 221), 3.5, .9, glass_clip)
rline(oval(0, -60, 43, 47) + [oval(0, -60, 43, 47)[0]], ink, 4.5)
for i in range(8):
    a = 2*math.pi*i/8
    p = T((52*math.cos(a), -60 + 56*math.sin(a)))
    dot(p[0], p[1], 3, (32, 70, 78))
    dot(p[0]-.9, p[1]-1, 1, (255, 251, 204))
arc = [(55*math.cos(a), -60+59*math.sin(a))
       for a in [math.pi+.10+i*1.3/39 for i in range(40)]]
rline(arc, (238, 251, 215), 3.2)

# Small fuselage hardware and graphic vent marks.
for xx in [-47, -29, -11]:
    rline([(xx, 48), (xx-1, 75)], ink, 6)
    rline([(xx+2.3, 49), (xx+1.3, 72)], (106, 181, 172), 1.6, .8)
for xx in [-68, 68]:
    for yy in [100, 139]:
        x, y = T((xx, yy))
        dot(x, y, 2.8, (30, 88, 99))
        dot(x-.6, y-1, 1, (255, 247, 205))
rline(curve((-76, 121), [((-49, 128), (-27, 129), (-15, 130))], 22),
      (52, 100, 106), 2.2, .7)

center_fin = curve((0, 91), [
    ((-13, 118), (-24, 145), (-23, 180)),
    ((-24, 220), (-16, 254), (0, 284)),
    ((16, 254), (24, 220), (23, 180)),
    ((24, 145), (13, 118), (0, 91))
], 17)
rshape(center_fin, (231, 59, 99), ink, 8)
rpoly([(0, 105), (-13, 160), (-13, 219), (0, 267)], (255, 129, 122))
rpoly([(6, 134), (16, 175), (16, 225), (2, 265)], (157, 33, 82))
rline([(-5, 130), (-13, 171), (-11, 207)], (255, 196, 157), 3.5)

# A few deliberate paint runs from the fin tips.
for local, length, color in [
    ((-192, 232), 36, (233, 68, 119)),
    ((185, 244), 43, (223, 55, 108)),
    ((178, 234), 23, (247, 104, 128))
]:
    x, y = T(local)
    line([(x, y), (x+.8, y+length)], color, 3.8, .87)
    dot(x+.8, y+length, 2.6, color, .9)

# Launch strokes and short bright accents around the bow.
for p, q, c, w in [
    ((-133, 260), (-153, 331), (112, 236, 205), 6),
    ((-146, 352), (-158, 390), (112, 236, 205), 4),
    ((123, 279), (133, 326), (255, 210, 91), 5)
]:
    rline([p, q], ink, w+5, .8)
    rline([p, q], c, w)
for p, q in [((675, 130), (688, 102)),
             ((715, 168), (748, 151)),
             ((627, 135), (616, 111))]:
    line([p, q], ink, 9, .8)
    line([p, q], (151, 235, 203), 4.5)

# Spray stipple inside the paint: this is a wall mural, not a smooth decal.
for k in range(1600):
    x, y = random.uniform(145, 865), random.uniform(205, 780)
    cc = random.choice([(7, 42, 57), (128, 222, 193), (123, 69, 86)])
    line([(x, y), (x+random.uniform(.2, 2.4), y+random.uniform(-.4, .4))],
         cc, random.uniform(.45, 1.4), random.uniform(.08, .24), cloud_clip)

for k in range(520):
    xx, yy = random.uniform(-108, 108), random.uniform(-300, 215)
    p = T((xx, yy))
    cc = random.choice([(78, 83, 75), (245, 251, 214), (110, 70, 57)])
    dot(p[0], p[1], random.uniform(.35, 1.0), cc,
        random.uniform(.09, .25), body_clip)

for k in range(110):
    xx, yy = random.uniform(-94, 94), random.uniform(-292, -147)
    p = T((xx, yy))
    dot(p[0], p[1], random.uniform(.5, 1.4),
        random.choice([(255, 171, 130), (132, 34, 69)]), .24, nose_clip)

# Brick relief carries faintly through the sprayed image.
# Original joints outside the mural simply become slightly more weathered.
for yy in courses:
    pts = [(0, yy+.5)]
    for x in range(32, W+33, 32):
        pts.append((x, yy+random.uniform(-.6, .6)))
    line(pts, (34, 29, 29), 3.2, .22)
    line([(x, y+2.2) for x, y in pts], (197, 165, 126), 1.1, .10)

for xa, xb, ya, yb, base in bricks:
    line([(xb+3, ya-1), (xb+3.3, (ya+yb)/2), (xb+3, yb+2)],
         (33, 29, 28), 2.4, .17)
    line([(xb+5, ya), (xb+5, yb)],
         (187, 149, 111), 1, .075)

# Small exposed-clay chips and scraped, imperfect edges in the broad paint.
for k in range(330):
    xa, xb, ya, yb, base = random.choice(bricks)
    x, y = random.uniform(xa+5, xb-5), random.uniform(ya+4, yb-4)
    length = random.uniform(.7, 4.2)
    line([(x, y), (x+length, y-.3)], base,
         random.uniform(.7, 1.7), random.uniform(.15, .38), cloud_clip)

for k in range(75):
    xx, yy = random.uniform(-100, 100), random.uniform(-270, 208)
    p, q = T((xx, yy)), T((xx+random.uniform(1, 3), yy+.3))
    line([p, q], (114, 79, 59), random.uniform(.7, 1.3), .28, body_clip)

# Final sparse, sharp aerosol flecks keep the silhouette lively.
for k in range(65):
    x, y = random.choice([(248, 310), (811, 571), (320, 771),
                          (738, 225), (193, 546), (448, 837)])
    x += random.gauss(0, 19)
    y += random.gauss(0, 24)
    dot(x, y, random.uniform(.65, 2.2),
        random.choice([(110, 228, 198), (248, 190, 67), (240, 87, 135)]),
        random.uniform(.45, .9))
