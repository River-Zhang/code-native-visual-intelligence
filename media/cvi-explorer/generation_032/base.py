random.seed(17)

# A quiet alpine lake, with the entire landscape repeated in its still water.
waterline = 590.0
reflection_scale = 0.965

def blend(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] * (1.0 - t) + b[i] * t) for i in range(3))

def reflection_color(c):
    return (int(c[0] * 0.69 + 4),
            int(c[1] * 0.78 + 7),
            int(c[2] * 0.82 + 8))

def reflected_point(x, y):
    yy = waterline + (waterline - y) * reflection_scale
    d = max(0.0, (yy - waterline) / (H - waterline))
    shift = (0.22 + 2.0 * d) * (math.sin(yy * 0.067) +
                                           0.38 * math.sin(yy * 0.177))
    shift += 0.45 * d * math.sin(yy * 0.37)
    return (x + shift, yy)

def reflected_path(points, closed=False):
    result = []
    count = len(points) if closed else len(points) - 1
    for i in range(count):
        a = points[i]
        b = points[(i + 1) % len(points)]
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 10.0))
        for j in range(steps):
            t = j / steps
            result.append(reflected_point(a[0] + (b[0] - a[0]) * t,
                                          a[1] + (b[1] - a[1]) * t))
    if not closed:
        result.append(reflected_point(points[-1][0], points[-1][1]))
    return result

def shape(points, color, opacity=1):
    canvas.polygon(points, color, opacity=opacity)
    canvas.polygon(reflected_path(points, True), reflection_color(color),
                   opacity=opacity)

def mark(points, color, width=1, opacity=1, clip=None):
    upper_clip = clip[0] if clip is not None else None
    lower_clip = clip[1] if clip is not None else None
    canvas.stroke(points, color, width=width, opacity=opacity, clip=upper_clip)
    canvas.stroke(reflected_path(points), reflection_color(color),
                  width=max(0.35, width * 0.97), opacity=opacity, clip=lower_clip)

clip_number = [0]
def paired_clip(points):
    clip_number[0] += 1
    name = "land_" + str(clip_number[0])
    return (canvas.clip(name, points),
            canvas.clip(name + "_water", reflected_path(points, True)))

def sky_color(y):
    t = max(0.0, min(1.0, y / waterline))
    return blend((66, 116, 157), (218, 229, 230), t ** 0.85)

# Open, softly graduated sky and its slightly darker reflection.
for y in range(H):
    if y <= waterline:
        color = sky_color(y)
    else:
        source_y = waterline - (y - waterline) / reflection_scale
        color = reflection_color(sky_color(source_y))
        color = blend(color, (61, 109, 126),
                      0.10 * math.exp(-(y - waterline) / 110.0))
    canvas.stroke([(0, y), (W, y)], color, width=1.5)

def cloud(cx, cy, rx, ry, strength):
    for j in range(-int(ry * 2), int(ry * 2) + 1):
        v = j / ry
        length = rx * math.exp(-0.53 * v * v)
        offset = 13 * math.sin(j * 0.11) + 5 * math.sin(j * 0.37)
        alpha = strength * math.exp(-1.6 * v * v)
        mark([(cx - length + offset, cy + j),
              (cx + length + offset, cy + j)],
             (244, 246, 240), 1.4, alpha)

cloud(815, 100, 222, 12, 0.13)
cloud(934, 123, 145, 7, 0.10)
cloud(137, 216, 177, 12, 0.14)
cloud(42, 302, 120, 13, 0.17)
cloud(966, 284, 150, 15, 0.13)

# The distant left-hand range.
far_left = [(-25, 551), (-25, 455), (17, 425), (49, 409),
            (78, 369), (101, 351), (125, 377), (151, 351),
            (175, 379), (201, 398), (239, 419), (281, 470),
            (340, 541), (352, 565)]
shape(far_left, (126, 153, 174))
flclip = paired_clip(far_left)
shape([(3, 439), (48, 410), (78, 369), (101, 351), (91, 394),
       (60, 424), (45, 451)], (207, 222, 228))
shape([(101, 351), (125, 377), (151, 351), (141, 389),
       (180, 433), (134, 417)], (178, 201, 216))
shape([(151, 351), (175, 379), (201, 398), (239, 419),
       (220, 430), (190, 414), (170, 400)], (222, 231, 232))
shape([(101, 351), (112, 394), (155, 457), (189, 497),
       (137, 465), (99, 413)], (108, 140, 165))
for i in range(130):
    x = random.uniform(-10, 300)
    y = random.uniform(378, 547)
    ln = random.uniform(8, 35)
    mark([(x, y), (x + ln * 0.22, y + ln * 0.45),
          (x + ln * 0.62, y + ln)],
         random.choice([(104, 135, 157), (167, 189, 203), (211, 222, 225)]),
         random.uniform(0.7, 2.0), random.uniform(0.15, 0.45), flclip)

# A second snowy massif, further back on the right.
right_range = [(565, 568), (611, 435), (655, 398), (700, 358),
               (724, 309), (749, 263), (761, 279), (780, 305),
               (800, 338), (815, 331), (829, 314), (844, 343),
               (864, 360), (891, 384), (930, 418), (955, 402),
               (974, 383), (1003, 401), (1040, 420), (1040, 570)]
shape(right_range, (155, 179, 195))
rrclip = paired_clip(right_range)
for y in range(264, 570, 2):
    c = blend((208, 224, 232), (114, 143, 160), (y - 264) / 306)
    mark([(560, y), (1040, y)], c, 2.2, 1, rrclip)

right_facets = [
    ([(749,263),(733,314),(710,361),(688,410),(655,459),(622,514),
      (673,478),(721,422),(754,350),(763,306)], (228,237,238)),
    ([(749,263),(763,289),(780,305),(801,338),(815,331),(793,387),
      (819,449),(854,520),(792,500),(761,423),(766,351)], (129,159,184)),
    ([(749,263),(756,309),(744,360),(756,400),(736,446),(723,481),
      (713,472),(729,411),(731,368),(744,311)], (244,246,239)),
    ([(829,314),(817,355),(800,386),(818,414),(844,449),(855,490),
      (870,515),(853,432),(839,385)], (224,234,236)),
    ([(829,314),(845,344),(866,362),(890,384),(931,419),
      (910,431),(871,404),(851,384)], (171,194,211)),
    ([(974,383),(956,412),(946,441),(909,479),(897,521),
      (955,479),(990,443),(1002,429)], (205,220,228)),
    ([(974,383),(1003,401),(1040,420),(1040,501),(1005,458)],
     (127,157,179)),
    ([(700,358),(676,419),(655,451),(680,442),(702,408),(718,389)],
     (174,198,213)),
    ([(789,363),(785,407),(803,456),(813,486),(834,510),(816,447)],
     (186,207,220)),
    ([(908,420),(887,446),(871,479),(858,511),(903,480),(934,443)],
     (144,173,193))
]
for points, color in right_facets:
    shape(points, color)

for i in range(350):
    x = random.uniform(621, 1040)
    y = random.uniform(321, 559)
    length = random.uniform(5, 37)
    dx = length * random.uniform(-0.55, 0.75)
    c = random.choice([(103, 133, 154), (136, 162, 181),
                       (204, 221, 232), (230, 238, 238)])
    mark([(x, y), (x + dx * 0.35, y + length * 0.4),
          (x + dx * 0.2 - 2, y + length * 0.63),
          (x + dx, y + length)], c, random.uniform(0.6, 2.0),
         random.uniform(0.12, 0.45), rrclip)

# Main mountain: a broken summit, sunlit snow to the left, blue gullies to the right.
left_outline = [(90,561),(145,492),(187,446),(218,403),(249,371),
                (273,378),(305,331),(327,294),(349,305),(376,252),
                (394,229),(410,199),(431,179),(444,151)]
right_outline = [(444,151),(452,156),(468,180),(481,207),(495,218),
                 (511,252),(535,281),(554,314),(575,294),(589,284),
                 (602,300),(624,338),(650,357),(668,391),(691,405),
                 (730,456),(781,529),(814,566)]
summit_rib = [(444,151),(449,188),(462,226),(457,251),(476,292),
              (484,318),(480,352),(500,392),(512,423),(516,458),
              (548,510),(570,563)]
main_outline = left_outline + right_outline[1:] + [(570,568),(280,568)]
shape(main_outline, (184, 205, 217))
main_clip = paired_clip(main_outline)

left_face = left_outline + summit_rib[1:] + [(280,568)]
right_face = right_outline + list(reversed(summit_rib[1:]))
lc = paired_clip(left_face)
rc = paired_clip(right_face)

for y in range(150, 569, 2):
    t = (y - 150) / 418.0
    mark([(75, y), (820, y)],
         blend((242,246,239), (126,150,165), t ** 1.65), 2.2, 1, lc)
    mark([(75, y), (820, y)],
         blend((161,187,207), (91,122,145), t ** 1.35), 2.2, 1, rc)

facets = [
    ([(444,151),(426,213),(409,250),(386,299),(364,351),(335,408),
      (306,451),(283,507),(248,546),(291,534),(333,463),(373,399),
      (400,334),(429,265)], (222,234,237)),
    ([(444,151),(449,188),(462,226),(457,251),(476,292),(484,318),
      (467,353),(450,368),(435,346),(444,305),(432,273),(435,222)],
     (246,248,240)),
    ([(431,179),(410,199),(394,229),(376,252),(349,305),(327,294),
      (345,335),(373,318),(392,282),(408,249)], (240,245,241)),
    ([(327,294),(305,331),(273,378),(249,371),(258,405),(282,403),
      (300,378),(319,349),(345,335)], (224,235,237)),
    ([(327,294),(333,331),(315,367),(305,397),(278,437),(248,470),
      (265,474),(296,443),(322,403),(345,366),(349,335)], (151,180,201)),
    ([(249,371),(218,403),(187,446),(165,473),(145,492),(177,481),
      (204,455),(225,424),(258,405)], (217,230,233)),
    ([(249,371),(258,405),(245,437),(228,467),(198,493),(196,516),
      (230,487),(257,461),(279,420)], (158,183,201)),
    ([(400,298),(382,344),(351,395),(337,435),(313,478),(306,500),
      (344,467),(363,417),(389,376),(414,321)], (176,202,219)),
    ([(431,242),(412,303),(410,337),(393,383),(382,424),(358,470),
      (345,514),(380,483),(405,432),(419,387),(430,343),(447,302)],
     (237,244,242)),
    ([(467,353),(449,385),(435,421),(409,456),(393,501),(368,547),
      (409,529),(441,477),(457,422),(480,379)], (225,237,239)),
    ([(480,352),(500,392),(512,423),(516,458),(548,510),(570,563),
      (534,535),(504,482),(480,441),(466,416)], (197,219,231)),
    ([(449,188),(462,226),(478,252),(490,294),(509,324),(522,354),
      (541,384),(548,421),(565,447),(552,389),(534,340),(514,306),
      (493,250),(468,199)], (113,147,177)),
    ([(468,180),(481,207),(495,218),(511,252),(535,281),(554,314),
      (530,300),(510,277),(491,242),(477,223)], (216,232,239)),
    ([(495,218),(496,252),(512,286),(520,323),(544,363),(566,407),
      (586,450),(603,470),(584,418),(558,371),(542,330),(523,286)],
     (181,209,228)),
    ([(462,226),(457,251),(476,292),(484,318),(480,352),(500,392),
      (512,423),(514,397),(501,354),(501,323),(482,283),(473,247)],
     (211,230,240)),
    ([(554,314),(575,294),(589,284),(580,321),(558,349),(550,380),
      (535,369),(540,338)], (232,242,243)),
    ([(589,284),(602,300),(624,338),(650,357),(668,391),(691,405),
      (730,456),(781,529),(814,566),(759,546),(708,479),(669,440),
      (627,387),(611,354),(592,321)], (133,165,189)),
    ([(589,284),(593,321),(609,357),(615,395),(650,440),(682,490),
      (699,508),(669,448),(636,399),(624,354),(603,315)],
     (225,238,242)),
    ([(575,309),(566,347),(572,380),(588,407),(611,457),(623,497),
      (646,525),(633,479),(610,427),(592,389),(587,355)], (191,215,231)),
    ([(650,357),(668,391),(691,405),(713,433),(700,434),(671,414),
      (656,392)], (216,232,237)),
    ([(668,391),(662,420),(678,454),(709,492),(740,535),(757,546),
      (733,502),(701,460),(687,422)], (184,209,226)),
    ([(273,467),(246,501),(216,526),(191,557),(235,556),(263,529),
      (291,490)], (167,190,204)),
    ([(365,465),(339,496),(323,538),(302,564),(338,561),(359,534),
      (380,483)], (192,212,223)),
    ([(443,474),(428,508),(409,550),(434,564),(460,539),(469,510)],
     (157,184,203)),
    ([(515,452),(500,475),(510,509),(531,547),(553,564),(539,517)],
     (147,176,197))
]
for points, color in facets:
    shape(points, color)

# Broken rock seams and fine parallel channels under the snow.
for i in range(500):
    y = random.uniform(248, 562)
    x = random.uniform(130, 490)
    length = random.uniform(5, 34) * (0.55 + (y - 240) / 380)
    dx = -length * random.uniform(0.30, 0.94)
    points = [(x, y),
              (x + dx * 0.28 + random.uniform(-2, 2), y + length * 0.27),
              (x + dx * 0.50 + 2, y + length * 0.53),
              (x + dx * 0.76 - 1, y + length * 0.78),
              (x + dx, y + length)]
    c = random.choice([(103,132,153),(119,146,166),(153,178,195),
                       (225,237,240),(241,246,241)])
    alpha = random.uniform(0.16, 0.46)
    if y < 310:
        alpha *= 0.60
    mark(points, c, random.uniform(0.55, 2.35), alpha, lc)

for i in range(500):
    y = random.uniform(217, 565)
    x = random.uniform(449, 797)
    length = random.uniform(6, 43)
    dx = length * random.uniform(0.13, 0.75)
    points = [(x, y), (x + dx * 0.28, y + length * 0.28),
              (x + dx * 0.40 - 2, y + length * 0.52),
              (x + dx * 0.71 + 1, y + length * 0.75),
              (x + dx, y + length)]
    c = random.choice([(78,111,139),(100,132,159),(146,178,200),
                       (206,228,240),(230,240,243)])
    mark(points, c, random.uniform(0.55, 2.25),
         random.uniform(0.12, 0.43), rc)

# Small horizontal shelves of exposed stone on the lower slopes.
for i in range(230):
    y = random.uniform(407, 561)
    x = random.uniform(142, 760)
    length = random.uniform(4, 20)
    c = random.choice([(85,113,135),(107,133,153),(132,156,173)])
    mark([(x, y), (x + length * 0.34, y - 1.4),
          (x + length * 0.62, y + 1.5), (x + length, y)],
         c, random.uniform(0.65, 2.0), random.uniform(0.18, 0.45), main_clip)
    if i % 3 == 0:
        mark([(x, y - 1.8), (x + length * 0.65, y - 1.2)],
             (224,235,239), 0.8, 0.4, main_clip)

# A few crisp snow ridges keep the summit luminous.
for points, width in [
    ([(444,153),(437,181),(429,202),(424,220)], 1.6),
    ([(444,155),(450,188),(461,223)], 1.1),
    ([(410,201),(396,232),(377,255),(361,283)], 1.3),
    ([(327,296),(312,325),(298,344)], 1.0),
    ([(589,286),(583,311),(571,332)], 1.2),
    ([(495,220),(505,248),(522,270)], 1.1)
]:
    mark(points, (250,250,242), width, 0.85)

# Forested foothills separate the pale peaks from the water.
left_hill = [(-20,590),(-20,516),(26,491),(61,476),(101,469),
             (139,478),(178,494),(211,510),(253,523),(294,541),
             (344,569),(365,590)]
right_hill = [(650,590),(671,554),(708,524),(749,506),(784,490),
              (817,480),(867,476),(909,487),(948,500),(982,506),
              (1024,498),(1040,590)]
shape(left_hill, (62, 91, 105))
shape(right_hill, (57, 86, 97))
lhc = paired_clip(left_hill)
rhc = paired_clip(right_hill)

for clip, xmin, xmax in [(lhc, -15, 366), (rhc, 650, 1040)]:
    for i in range(250):
        x = random.uniform(xmin, xmax)
        y = random.uniform(477, 587)
        h = random.uniform(4, 17)
        col = random.choice([(46,76,87),(73,101,110),(84,110,116)])
        mark([(x, y), (x, y - h)], col, random.uniform(1.0, 3.2),
             random.uniform(0.28, 0.7), clip)
        if i % 3 == 0:
            mark([(x - h * 0.22, y - h * 0.22),
                  (x, y - h * 0.65),
                  (x + h * 0.2, y - h * 0.1)],
                 col, 1.3, 0.5, clip)

forest_base = [(0,559),(74,554),(147,551),(223,559),(301,565),
               (366,560),(425,556),(486,561),(548,559),(616,556),
               (681,562),(748,554),(818,550),(899,549),(970,554),
               (1024,551),(1024,590),(0,590)]
shape(forest_base, (36, 68, 70))

def pine(x, base, height, spread, color, detailed=False):
    top = base - height
    lean = random.uniform(-0.026, 0.026) * height
    levels = 11 if height > 70 else 7
    left = [(x + lean, top)]
    right = [(x + lean, top)]
    tiers = []
    for k in range(1, levels + 1):
        t = k / (levels + 1)
        yy = top + t * height
        center = x + lean * (1.0 - t)
        wide = spread * 0.5 * (t ** 0.88)
        wl = wide * random.uniform(0.80, 1.14)
        wr = wide * random.uniform(0.82, 1.14)
        left.extend([(center - wl * 0.56, yy - height * 0.036),
                     (center - wl, yy + height * random.uniform(0.004,0.024)),
                     (center - wl * 0.71, yy + height * 0.031)])
        right.extend([(center + wr * 0.55, yy - height * 0.032),
                      (center + wr, yy + height * random.uniform(0.004,0.025)),
                      (center + wr * 0.69, yy + height * 0.030)])
        tiers.append((center, yy, wl, wr))
    points = left + [(x - spread * 0.17, base - 1),
                     (x + spread * 0.16, base - 1)] + list(reversed(right))
    shape(points, color)
    if detailed:
        trunk_color = blend(color, (116,111,86), 0.38)
        mark([(x, base), (x + lean * 0.35, top + height * 0.63),
              (x + lean * 0.8, top + height * 0.17)],
             trunk_color, max(0.7, height * 0.011), 0.7)
        for center, yy, wl, wr in tiers:
            light = blend(color, (104,130,100), random.uniform(0.19,0.36))
            medium = blend(color, (74,101,83), random.uniform(0.12,0.29))
            branch_width = max(0.7, height * random.uniform(0.009,0.016))
            mark([(center, yy - height * 0.023),
                  (center - wl * 0.47, yy + height * 0.007),
                  (center - wl * 0.96, yy + height * 0.014)],
                 light, branch_width, 0.70)
            mark([(center, yy - height * 0.018),
                  (center + wr * 0.57, yy + height * 0.008),
                  (center + wr * 0.93, yy + height * 0.022)],
                 medium, branch_width, 0.67)
            if height > 85:
                for side, branch in [(-1, wl), (1, wr)]:
                    for j in range(2):
                        t = random.uniform(0.35, 0.90)
                        xx = center + side * branch * t
                        yb = yy + height * 0.012
                        mark([(xx - side * height * 0.017, yb - height * 0.028),
                              (xx, yb),
                              (xx + side * height * 0.025, yb + height * 0.005)],
                             light if side < 0 else medium,
                             max(0.55, height * 0.0055), 0.62)

# Two overlapping rows of smaller trees give the distant bank depth.
for i in range(133):
    x = i * 7.9 + random.uniform(-4, 4)
    base = 571 + random.uniform(-3, 5)
    height = random.uniform(13, 32)
    color = random.choice([(53,83,86),(47,78,82),(60,88,89),(43,75,78)])
    pine(x, base, height, height * random.uniform(0.36, 0.58), color, False)

# A very restrained wisp of cool air at the mountain's foot.
for k in range(9):
    yy = 551 + k * 1.4
    mark([(289 + k * 7, yy), (728 - k * 8, yy)],
         (181,203,207), 2.0, 0.025)

for i in range(103):
    x = i * 10.1 + random.uniform(-5, 5)
    base = 585 + random.uniform(-2, 3)
    height = random.uniform(24, 52)
    if 340 < x < 680:
        height *= 0.81
    color = random.choice([(27,61,61),(32,67,65),(35,70,67),
                           (25,57,58),(40,73,68)])
    pine(x, base, height, height * random.uniform(0.37, 0.59),
         color, i % 3 == 0)

# Larger, individually articulated firs on the nearer edges of the shore.
foreground_trees = [
    (-13,588,143,67),(22,588,151,62),(65,588,190,70),
    (108,588,147,62),(149,588,124,63),(185,588,100,49),
    (221,588,72,40),(254,587,55,30),
    (777,588,54,30),(811,588,79,39),(849,588,115,49),
    (889,588,153,60),(938,588,202,74),(984,588,166,74),
    (1027,588,181,74)
]
for x, base, height, spread in foreground_trees:
    color = random.choice([(19,45,43),(23,50,46),(23,51,47),
                           (20,47,45),(28,55,49)])
    pine(x, base, height, spread, color, True)

# Low undergrowth fills the foot of the trees without hiding the water's edge.
for i in range(43):
    side = random.choice([0, 1])
    x = random.uniform(-10, 267) if side == 0 else random.uniform(765, 1037)
    height = random.uniform(14, 37)
    pine(x, 589, height, height * random.uniform(0.60, 0.90),
         random.choice([(27,51,44),(34,59,46),(41,66,51)]), False)

shore = [(0,585),(63,586),(118,584),(179,587),(230,586),(285,589),
         (351,586),(422,588),(489,587),(548,589),(618,586),(682,588),
         (744,587),(805,585),(869,586),(924,584),(978,586),(1024,585),
         (1024,591),(950,591),(865,590),(770,592),(674,590),(584,592),
         (491,590),(405,591),(317,590),(232,592),(142,590),(61,591),(0,592)]
shape(shore, (39, 57, 50))

# Small stones and moss catch the light along the narrow bank.
for i in range(76):
    x = random.uniform(0, 1024)
    y = random.uniform(585, 589)
    if 300 < x < 725 and random.random() < 0.68:
        continue
    rx = random.uniform(1.6, 6.7)
    ry = random.uniform(0.7, 2.0)
    color = random.choice([(101,112,98),(122,129,111),(80,94,79),
                           (146,148,125),(72,86,74)])
    points = [(x-rx,y),(x-rx*.55,y-ry),(x+rx*.23,y-ry*.9),
              (x+rx,y-ry*.1),(x+rx*.8,y+ry*.55),(x-rx*.7,y+ry*.5)]
    shape(points, color, 0.88)

for i in range(60):
    x = random.uniform(0, 1024)
    if 270 < x < 760:
        continue
    y = random.uniform(583, 589)
    mark([(x, y), (x + random.uniform(-2, 2), y-random.uniform(2, 6))],
         (108,119,83), 0.65, 0.55)

# The reflections remain legible: just a few fine, nearly horizontal disturbances.
for y in range(594, 1024, 3):
    d = (y - waterline) / (H - waterline)
    opacity = 0.018 + 0.018 * d
    canvas.stroke([(0, y), (W, y)],
                  (67,112,132), width=1.0, opacity=opacity)

for i in range(680):
    y = random.uniform(596, 1024)
    x = random.uniform(-30, 1024)
    d = (y - waterline) / (H - waterline)
    length = random.uniform(4, 30) + random.uniform(0, 38) * d
    color = random.choice([(126,164,180),(164,191,201),
                           (45,87,110),(72,119,142)])
    alpha = random.uniform(0.04, 0.15)
    canvas.stroke([(x, y), (x + length * 0.46, y - 0.25),
                   (x + length, y)],
                  color, width=random.uniform(0.5, 1.05), opacity=alpha)

# Longer ripples lie mostly over open, blue water between the reflected trees.
for i in range(70):
    y = random.uniform(668, 1018)
    x = random.choice([random.uniform(0, 225), random.uniform(790, 1010)])
    length = random.uniform(20, 97)
    color = random.choice([(148,181,194),(45,91,119),(109,153,174)])
    canvas.stroke([(x, y),(min(1024, x+length), y)],
                  color, width=random.uniform(0.55, 1.1),
                  opacity=random.uniform(0.07, 0.16))

# Broken silver threads immediately beyond the shore.
for i in range(55):
    x = random.uniform(0, 1024)
    y = random.uniform(593, 614)
    length = random.uniform(6, 44)
    canvas.stroke([(x, y), (x + length, y)],
                  (145,173,176), width=0.65,
                  opacity=random.uniform(0.10, 0.25))

# Faint foreground surface glints, never enough to obscure the snowy reflection.
for i in range(95):
    x = random.uniform(20, 1004)
    y = random.uniform(870, 1023)
    length = random.uniform(2, 13)
    canvas.stroke([(x, y), (x + length, y)],
                  (185,207,216), width=0.6,
                  opacity=random.uniform(0.06, 0.16))
