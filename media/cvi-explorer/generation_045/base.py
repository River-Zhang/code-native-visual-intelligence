# Luminous, hand-cut stained glass, with a quiet, closed-mouthed rex.
rng = random.Random(26)

def bounded(v):
    return max(0, min(255, int(v)))

def bezier(start, segments, steps=12):
    points = [start]
    p = start
    for a, b, q in segments:
        for k in range(1, steps + 1):
            t = k / steps
            s = 1.0 - t
            points.append((
                s*s*s*p[0] + 3*s*s*t*a[0] + 3*s*t*t*b[0] + t*t*t*q[0],
                s*s*s*p[1] + 3*s*s*t*a[1] + 3*s*t*t*b[1] + t*t*t*q[1]
            ))
        p = q
    return points

def area_of(poly):
    return abs(sum(poly[i][0] * poly[(i+1) % len(poly)][1]
                   - poly[(i+1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) * 0.5

def lead(points, width=6, closed=True):
    if len(points) < 2:
        return
    path = points + [points[0]] if closed else points
    canvas.stroke(path, (10, 20, 23), width=width)
    canvas.stroke([(x-0.65, y-0.75) for x, y in path],
                  (83, 87, 72), width=1.05, opacity=0.55)

panel_number = 0

def glass(poly, color, edge=5.5, texture=True):
    global panel_number
    if len(poly) < 3 or area_of(poly) < 2:
        return
    panel_number += 1
    canvas.polygon(poly, color)
    region = canvas.clip("glass_" + str(panel_number), poly)
    if texture:
        minx = min(p[0] for p in poly)
        maxx = max(p[0] for p in poly)
        miny = min(p[1] for p in poly)
        maxy = max(p[1] for p in poly)
        phase = rng.uniform(0, 6.28)
        n = len(poly)
        # Soft mottling in the glass itself, not shadows painted on its surface.
        for yy in range(max(0, int(miny)+2), min(H, int(maxy)+1), 7):
            y = yy + 0.25
            cuts = []
            for i in range(n):
                x1, y1 = poly[i]
                x2, y2 = poly[(i+1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    cuts.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
            cuts.sort()
            for j in range(0, len(cuts)-1, 2):
                left, right = cuts[j], cuts[j+1]
                if right-left < 0.3:
                    continue
                count = max(1, int(math.ceil((right-left)/17.0)))
                for k in range(count):
                    xa = left + (right-left)*k/count
                    xb = left + (right-left)*(k+1)/count
                    x = (xa+xb)*0.5
                    glow = (0.982
                            + 0.064*math.sin(x*0.025+y*0.019+phase)
                            + 0.043*math.sin(x*0.067-y*0.041+phase*1.7)
                            + 0.025*math.sin(x*0.113+y*0.089)
                            + rng.uniform(-0.012, 0.012))
                    c = tuple(bounded(v*glow) for v in color)
                    canvas.stroke([(xa, y), (xb, y)], c,
                                  width=8.2, clip=region)
        # Sparse bubbles and fine mineral streaks catch the transmitted light.
        count = min(36, max(2, int(area_of(poly)/750)))
        for k in range(count):
            x = rng.uniform(minx, maxx)
            y = rng.uniform(miny, maxy)
            length = rng.uniform(2, 13)
            light = tuple(bounded(v*0.55+113) for v in color)
            canvas.stroke([(x, y), (x+length*0.45, y-length)],
                          light, width=rng.uniform(0.65, 1.5),
                          opacity=rng.uniform(0.08, 0.2), clip=region)
    if edge:
        lead(poly, edge)

def half_clip(poly, a, b, c):
    if not poly:
        return []
    out = []
    previous = poly[-1]
    dp = a*previous[0] + b*previous[1] - c
    pin = dp <= 0.00001
    for current in poly:
        dc = a*current[0] + b*current[1] - c
        cin = dc <= 0.00001
        if cin != pin:
            denominator = dp-dc
            if abs(denominator) > 0.0000001:
                t = dp/denominator
                out.append((previous[0]+t*(current[0]-previous[0]),
                            previous[1]+t*(current[1]-previous[1])))
        if cin:
            out.append(current)
        previous, dp, pin = current, dc, cin
    return out

def mosaic(shape, sites, edge=5.5, silhouette=0):
    for i, (sx, sy, color) in enumerate(sites):
        cell = shape[:]
        for j, (tx, ty, unused) in enumerate(sites):
            if i == j:
                continue
            cell = half_clip(cell, 2*(tx-sx), 2*(ty-sy),
                             tx*tx+ty*ty-sx*sx-sy*sy)
            if len(cell) < 3:
                break
        if len(cell) >= 3:
            glass(cell, color, edge)
    if silhouette:
        lead(shape, silhouette)

# The window fills the entire canvas: deep blue, irregular panes.
sky_colors = [
    (34, 74, 125), (35, 91, 146), (37, 112, 153),
    (41, 132, 159), (47, 101, 148), (63, 85, 140),
    (54, 143, 170), (45, 117, 145), (64, 154, 173)
]
sky_sites = []
for row in range(8):
    for col in range(8):
        x = (col+0.5)*128 + rng.uniform(-36, 36)
        y = (row+0.5)*128 + rng.uniform(-35, 35)
        c = sky_colors[rng.randrange(len(sky_colors))]
        if row > 4:
            c = (c[0]+8, c[1]+9, c[2]-6)
        sky_sites.append((x, y, c))
mosaic([(0, 0), (W, 0), (W, H), (0, H)], sky_sites, 5.8)

# An amber sun, assembled from radiating pieces, frames the peaceful head.
sunx, suny = 735, 296
outer_r, inner_r = 225, 204
sun_ring_colors = [
    (231, 164, 54), (241, 187, 73), (204, 127, 38),
    (248, 204, 99), (218, 147, 43)
]
for i in range(28):
    a = 2*math.pi*i/28
    b = 2*math.pi*(i+1)/28
    poly = []
    for k in range(6):
        t = a+(b-a)*k/5
        poly.append((sunx+outer_r*math.cos(t), suny+outer_r*math.sin(t)))
    for k in range(5, -1, -1):
        t = a+(b-a)*k/5
        poly.append((sunx+inner_r*math.cos(t), suny+inner_r*math.sin(t)))
    glass(poly, sun_ring_colors[i % len(sun_ring_colors)], 4.5)

sun_colors = [
    (244, 199, 93), (244, 211, 121), (236, 183, 68),
    (251, 222, 137), (239, 196, 100), (247, 210, 105)
]
for i in range(16):
    a = 2*math.pi*i/16
    b = 2*math.pi*(i+1)/16
    poly = [(sunx-13, suny+12)]
    for k in range(10):
        t = a+(b-a)*k/9
        poly.append((sunx+inner_r*math.cos(t), suny+inner_r*math.sin(t)))
    glass(poly, sun_colors[i % len(sun_colors)], 4.8)
sun_outline = [(sunx+outer_r*math.cos(2*math.pi*i/140),
                suny+outer_r*math.sin(2*math.pi*i/140)) for i in range(140)]
lead(sun_outline, 7)

# Distant rolling hills, also made of glass rather than painted scenery.
distant_hill = bezier((0, 679), [
    ((88, 648), (128, 614), (199, 637)),
    ((266, 660), (315, 726), (385, 707)),
    ((460, 689), (505, 630), (590, 661)),
    ((680, 689), (723, 643), (794, 626)),
    ((875, 603), (953, 641), (1024, 610))
], 10) + [(1024, 1024), (0, 1024)]
hill_palette = [
    (112, 91, 128), (132, 102, 130), (152, 112, 130),
    (104, 104, 139), (171, 129, 132), (117, 122, 146)
]
sites = []
for i in range(13):
    sites.append((i*88-10, 700+rng.uniform(-35, 45),
                  hill_palette[i % len(hill_palette)]))
for i in range(7):
    sites.append((i*170+20, 911, (91, 116, 133)))
mosaic(distant_hill, sites, 5.5, 7)

middle_hill = bezier((0, 770), [
    ((98, 743), (167, 777), (254, 795)),
    ((359, 815), (451, 752), (556, 760)),
    ((687, 771), (731, 696), (832, 704)),
    ((912, 705), (968, 743), (1024, 736))
], 12) + [(1024, 1024), (0, 1024)]
meadow_colors = [
    (52, 126, 119), (69, 144, 129), (82, 151, 126),
    (54, 113, 113), (98, 153, 124), (74, 132, 109),
    (105, 161, 133)
]
sites = []
for row in range(2):
    for col in range(9):
        sites.append((col*127+rng.uniform(-22, 22),
                      797+row*166+rng.uniform(-25, 25),
                      meadow_colors[(col+row*3) % len(meadow_colors)]))
mosaic(middle_hill, sites, 5.5, 7)

ground = bezier((0, 911), [
    ((151, 865), (255, 902), (366, 905)),
    ((483, 911), (568, 875), (691, 881)),
    ((834, 877), (914, 901), (1024, 869))
], 13) + [(1024, 1024), (0, 1024)]
ground_colors = [
    (49, 103, 103), (64, 119, 109), (103, 137, 110),
    (129, 151, 113), (80, 125, 109), (162, 159, 105)
]
sites = []
for row in range(2):
    for col in range(9):
        sites.append((col*128+rng.uniform(-22, 22),
                      913+row*108+rng.uniform(-15, 15),
                      ground_colors[(col+2*row) % len(ground_colors)]))
mosaic(ground, sites, 5.5, 6.5)

# Far hind leg: subdued green pieces distinguish it from the nearer leg.
far_leg = bezier((540, 575), [
    ((574, 570), (612, 603), (626, 643)),
    ((640, 672), (617, 696), (612, 718)),
    ((610, 750), (629, 784), (642, 808)),
    ((663, 812), (699, 819), (714, 833)),
    ((732, 838), (737, 850), (721, 857)),
    ((692, 862), (650, 863), (623, 859)),
    ((602, 857), (596, 845), (589, 820)),
    ((580, 784), (561, 750), (560, 725)),
    ((548, 706), (526, 680), (522, 650)),
    ((515, 619), (522, 590), (540, 575))
], 10)
mosaic(far_leg, [
    (563, 605, (46, 112, 89)),
    (602, 652, (69, 133, 96)),
    (557, 676, (36, 99, 87)),
    (590, 720, (87, 143, 104)),
    (589, 774, (62, 120, 96)),
    (624, 815, (116, 153, 104)),
    (658, 842, (84, 132, 95)),
    (705, 843, (140, 160, 112))
], 5.8, 8.5)

# A continuous silhouette joins the tapering tail, broad body, and thick neck.
body = bezier((661, 299), [
    ((638, 300), (627, 323), (619, 346)),
    ((600, 385), (574, 419), (541, 436)),
    ((493, 427), (430, 422), (384, 445)),
    ((356, 458), (342, 483), (321, 487)),
    ((272, 488), (226, 468), (183, 439)),
    ((135, 406), (94, 365), (57, 370)),
    ((49, 371), (43, 375), (46, 381)),
    ((91, 411), (119, 459), (164, 497)),
    ((211, 541), (269, 577), (332, 593)),
    ((358, 616), (393, 639), (432, 652)),
    ((474, 673), (527, 672), (563, 653)),
    ((613, 628), (634, 589), (647, 555)),
    ((669, 540), (683, 518), (694, 483)),
    ((703, 447), (719, 416), (745, 389)),
    ((743, 349), (712, 315), (687, 303)),
    ((678, 300), (669, 299), (661, 299))
], 10)
body_sites = [
    (77, 389, (103, 161, 101)),
    (125, 425, (128, 177, 106)),
    (173, 476, (71, 143, 108)),
    (229, 492, (105, 161, 91)),
    (258, 546, (40, 124, 103)),
    (307, 526, (76, 157, 111)),
    (344, 574, (53, 128, 98)),
    (363, 485, (126, 171, 81)),
    (413, 453, (160, 183, 76)),
    (467, 459, (132, 173, 66)),
    (527, 454, (109, 162, 67)),
    (581, 410, (125, 174, 76)),
    (624, 351, (143, 181, 84)),
    (669, 333, (167, 190, 94)),
    (687, 390, (192, 197, 104)),
    (675, 447, (203, 203, 114)),
    (657, 500, (197, 194, 104)),
    (614, 464, (127, 172, 84)),
    (559, 510, (76, 148, 84)),
    (483, 516, (66, 143, 89)),
    (413, 516, (88, 155, 94)),
    (377, 572, (70, 141, 102)),
    (439, 577, (54, 132, 89)),
    (511, 579, (89, 148, 83)),
    (598, 551, (153, 176, 88)),
    (579, 612, (172, 185, 99)),
    (529, 642, (146, 166, 86)),
    (463, 636, (113, 153, 82)),
    (402, 623, (58, 126, 89))
]
mosaic(body, body_sites, 5.8, 9)

# Powerful near thigh and planted, three-toed foot.
near_leg = bezier((401, 558), [
    ((425, 542), (459, 551), (484, 574)),
    ((510, 597), (527, 626), (522, 650)),
    ((519, 682), (487, 716), (467, 747)),
    ((455, 771), (463, 809), (479, 838)),
    ((495, 843), (516, 844), (535, 854)),
    ((553, 852), (576, 862), (590, 875)),
    ((599, 889), (577, 894), (553, 885)),
    ((536, 898), (502, 898), (477, 891)),
    ((448, 890), (438, 875), (434, 846)),
    ((427, 824), (414, 801), (414, 777)),
    ((411, 748), (423, 724), (428, 704)),
    ((412, 686), (390, 655), (380, 625)),
    ((369, 598), (379, 573), (401, 558))
], 11)
mosaic(near_leg, [
    (421, 576, (130, 167, 76)),
    (477, 593, (153, 180, 80)),
    (403, 628, (82, 144, 86)),
    (463, 647, (112, 160, 72)),
    (496, 670, (173, 185, 90)),
    (449, 703, (94, 145, 74)),
    (445, 754, (138, 167, 86)),
    (439, 804, (168, 182, 99)),
    (463, 848, (157, 174, 94)),
    (508, 866, (186, 187, 108)),
    (561, 874, (165, 171, 96))
], 5.8, 9)

# Far little arm, then the nearer two-fingered arm.
far_arm = bezier((678, 480), [
    ((691, 486), (694, 507), (691, 526)),
    ((698, 537), (712, 539), (723, 548)),
    ((733, 555), (736, 567), (728, 572)),
    ((719, 573), (716, 560), (709, 558)),
    ((695, 560), (681, 547), (672, 533)),
    ((665, 514), (665, 491), (678, 480))
], 8)
mosaic(far_arm, [
    (681, 499, (95, 140, 79)),
    (687, 535, (121, 151, 84)),
    (721, 554, (155, 169, 99))
], 5, 7)

near_arm = bezier((628, 486), [
    ((638, 480), (648, 489), (642, 507)),
    ((637, 517), (639, 531), (650, 537)),
    ((662, 543), (679, 546), (686, 555)),
    ((693, 563), (695, 576), (686, 579)),
    ((679, 580), (677, 565), (669, 562)),
    ((662, 559), (657, 560), (660, 564)),
    ((669, 571), (678, 583), (672, 591)),
    ((665, 599), (659, 584), (652, 578)),
    ((640, 570), (619, 559), (612, 546)),
    ((603, 528), (608, 499), (628, 486))
], 9)
mosaic(near_arm, [
    (625, 506, (183, 186, 94)),
    (625, 539, (148, 165, 82)),
    (656, 549, (203, 196, 111)),
    (682, 569, (183, 176, 99)),
    (664, 583, (197, 186, 112))
], 4.6, 7.3)

# Short, pale horn tips, not extended threatening claws.
glass(bezier((684, 568), [
    ((690, 568), (693, 575), (688, 582)),
    ((683, 580), (681, 574), (684, 568))
], 6), (224, 211, 160), 3.5)
glass(bezier((666, 583), [
    ((672, 582), (677, 588), (672, 596)),
    ((668, 595), (664, 588), (666, 583))
], 6), (224, 211, 160), 3.5)

# The broad tyrannosaur skull: blunt muzzle, deep jaw, no bared teeth.
head = bezier((630, 256), [
    ((646, 230), (682, 216), (720, 218)),
    ((753, 218), (773, 236), (798, 239)),
    ((834, 237), (875, 247), (890, 265)),
    ((902, 279), (902, 300), (904, 321)),
    ((904, 344), (888, 361), (867, 366)),
    ((859, 384), (843, 400), (808, 405)),
    ((776, 410), (747, 406), (722, 393)),
    ((690, 390), (656, 379), (643, 355)),
    ((625, 330), (620, 281), (630, 256))
], 12)
head_sites = [
    (651, 257, (153, 177, 73)),
    (690, 232, (191, 195, 83)),
    (746, 236, (207, 199, 93)),
    (711, 282, (164, 184, 83)),
    (655, 308, (115, 161, 77)),
    (677, 352, (137, 169, 85)),
    (752, 325, (182, 193, 99)),
    (786, 271, (192, 195, 86)),
    (834, 263, (207, 200, 91)),
    (882, 288, (187, 186, 82)),
    (840, 324, (213, 206, 109)),
    (883, 344, (194, 184, 91)),
    (843, 379, (201, 193, 115)),
    (785, 385, (212, 207, 128)),
    (731, 370, (182, 187, 107))
]
mosaic(head, head_sites, 5.6, 9)

# A soft brow and a gently open amber eye.
brow = bezier((680, 267), [
    ((694, 255), (713, 253), (730, 264))
], 18)
canvas.stroke(brow, (29, 48, 32), width=5.5)
canvas.stroke([(x, y-2.3) for x, y in brow],
              (222, 213, 124), width=2.0, opacity=0.75)

eye_shape = bezier((689, 279), [
    ((699, 268), (720, 267), (731, 279)),
    ((720, 291), (701, 292), (689, 279))
], 14)
glass(eye_shape, (230, 182, 69), 4.8)
canvas.ellipse(710, 279, 8.0, 10.4, (20, 35, 30))
canvas.ellipse(707.2, 275.2, 2.6, 2.6, (255, 242, 193))
lower_lid = bezier((692, 282), [
    ((704, 291), (718, 292), (729, 281))
], 12)
canvas.stroke(lower_lid, (62, 77, 40), width=2.5)

# The small nostril is an inlaid piece of dark glass.
nostril = bezier((856, 286), [
    ((859, 279), (871, 279), (875, 284)),
    ((877, 291), (860, 293), (856, 286))
], 8)
glass(nostril, (47, 66, 39), 3.2, False)
canvas.stroke([(860, 281), (867, 280)], (225, 211, 122),
              width=1.4, opacity=0.8)

# Relaxed, completely closed mouth; the very slight curve suggests contentment.
mouth = bezier((739, 350), [
    ((756, 356), (775, 359), (791, 357)),
    ((822, 354), (855, 353), (877, 344)),
    ((888, 341), (895, 336), (901, 329))
], 15)
canvas.stroke(mouth, (22, 39, 29), width=5.4)
canvas.stroke([(x, y+3.0) for x, y in mouth[:-12]],
              (233, 216, 139), width=1.5, opacity=0.64)
corner = bezier((735, 343), [
    ((732, 348), (735, 355), (743, 357))
], 12)
canvas.stroke(corner, (40, 58, 31), width=3.1)

# A few tiny olive glass inlays suggest the texture of the cheek.
for x, y, r in [(672, 326, 4.1), (684, 339, 3.6), (700, 347, 3.2)]:
    canvas.ellipse(x, y, r+1.3, r+0.9, (53, 80, 43))
    canvas.ellipse(x-0.3, y-0.5, r-0.3, r-0.5, (173, 185, 92))

# Lead divisions between the relaxed toes.
toe_line = bezier((483, 866), [
    ((516, 863), (547, 868), (572, 878))
], 12)
lead(toe_line, 4.3, False)
toe_line = bezier((479, 879), [
    ((502, 878), (527, 884), (544, 888))
], 12)
lead(toe_line, 4, False)
lead(bezier((643, 840), [
    ((668, 835), (690, 841), (711, 850))
], 12), 4, False)

claw_shapes = [
    [(579, 870), (592, 876), (591, 884), (576, 882)],
    [(549, 882), (562, 887), (555, 894), (542, 890)],
    [(521, 889), (532, 892), (527, 897), (516, 894)],
    [(719, 836), (730, 842), (729, 850), (714, 847)],
    [(700, 850), (712, 853), (705, 860), (694, 857)]
]
for poly in claw_shapes:
    glass(poly, (219, 207, 158), 3.3)

# Framing vegetation: long botanical pieces of jade and honey glass.
def leaf(base, tip, spread, color, bend=0):
    dx, dy = tip[0]-base[0], tip[1]-base[1]
    length = math.sqrt(dx*dx+dy*dy)
    nx, ny = -dy/length, dx/length
    c1 = (base[0]+dx*0.24+nx*(spread+bend),
          base[1]+dy*0.24+ny*(spread+bend))
    c2 = (base[0]+dx*0.73+nx*spread*0.70,
          base[1]+dy*0.73+ny*spread*0.70)
    c3 = (base[0]+dx*0.72-nx*spread*0.50,
          base[1]+dy*0.72-ny*spread*0.50)
    c4 = (base[0]+dx*0.21-nx*spread*0.65,
          base[1]+dy*0.21-ny*spread*0.65)
    shape = bezier(base, [(c1, c2, tip), (c3, c4, base)], 10)
    glass(shape, color, 4.8)
    vein = bezier(base, [
        ((base[0]+dx*0.30+nx*2, base[1]+dy*0.30+ny*2),
         (base[0]+dx*0.65, base[1]+dy*0.65), tip)
    ], 10)
    canvas.stroke(vein, (35, 65, 46), width=2.3)

left_stem = bezier((124, 1024), [
    ((146, 946), (125, 864), (114, 778))
], 30)
canvas.stroke(left_stem, (12, 29, 27), width=10)
canvas.stroke(left_stem, (146, 165, 88), width=4)
left_leaves = [
    ((132, 978), (30, 932), 24, (142, 163, 73)),
    ((136, 952), (226, 909), 23, (172, 178, 83)),
    ((136, 923), (37, 870), 24, (104, 151, 78)),
    ((133, 897), (203, 849), 20, (174, 180, 87)),
    ((128, 870), (50, 817), 20, (131, 166, 80)),
    ((122, 838), (173, 786), 17, (198, 187, 91)),
    ((116, 803), (102, 746), 16, (164, 176, 81))
]
for base, tip, spread, color in left_leaves:
    leaf(base, tip, spread, color)

right_stem = bezier((940, 1024), [
    ((918, 940), (940, 844), (905, 756))
], 30)
canvas.stroke(right_stem, (12, 29, 27), width=10)
canvas.stroke(right_stem, (150, 165, 88), width=4)
right_leaves = [
    ((934, 981), (835, 945), 24, (146, 157, 71)),
    ((930, 949), (1012, 907), 26, (180, 175, 77)),
    ((931, 918), (847, 863), 23, (121, 153, 77)),
    ((930, 881), (1000, 825), 22, (187, 181, 85)),
    ((922, 845), (850, 788), 20, (143, 165, 79)),
    ((915, 812), (962, 755), 19, (199, 186, 91)),
    ((905, 771), (889, 719), 14, (160, 172, 78))
]
for base, tip, spread, color in right_leaves:
    leaf(base, tip, spread, color)

# Low leaves and three small, warm wildflowers complete the tranquil setting.
leaf((309, 1024), (254, 965), 19, (118, 152, 91))
leaf((309, 1024), (366, 963), 17, (156, 170, 94))
leaf((753, 1024), (700, 966), 20, (119, 149, 83))
leaf((753, 1024), (810, 969), 19, (171, 173, 94))

def flower(cx, cy, size, bottom):
    stem = bezier((cx+5, bottom), [
        ((cx-6, bottom-28), (cx+8, cy+29), (cx, cy))
    ], 15)
    canvas.stroke(stem, (18, 39, 34), width=6)
    canvas.stroke(stem, (125, 157, 98), width=2.4)
    petal_colors = [
        (238, 197, 143), (231, 165, 126), (244, 207, 157),
        (218, 143, 115), (239, 185, 140)
    ]
    for i in range(5):
        a = -math.pi/2 + i*2*math.pi/5
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -uy, ux
        base = (cx-ux*2, cy-uy*2)
        tip = (cx+ux*size, cy+uy*size)
        p1 = (cx+ux*size*0.35+vx*size*0.57,
              cy+uy*size*0.35+vy*size*0.57)
        p2 = (cx+ux*size*1.02+vx*size*0.43,
              cy+uy*size*1.02+vy*size*0.43)
        p3 = (cx+ux*size*1.02-vx*size*0.43,
              cy+uy*size*1.02-vy*size*0.43)
        p4 = (cx+ux*size*0.35-vx*size*0.57,
              cy+uy*size*0.35-vy*size*0.57)
        glass(bezier(base, [(p1, p2, tip), (p3, p4, base)], 7),
              petal_colors[i], 3.7)
    canvas.ellipse(cx, cy, size*0.27+2, size*0.27+2, (31, 44, 30))
    canvas.ellipse(cx, cy, size*0.27, size*0.27, (222, 171, 61))
    canvas.ellipse(cx-1.5, cy-2, 2.1, 2.1, (255, 222, 123))

flower(238, 904, 20, 1000)
flower(298, 972, 15, 1024)
flower(790, 922, 19, 1018)
