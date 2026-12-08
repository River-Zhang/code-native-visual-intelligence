random.seed(19)

# Soft, completely defocused garden behind the sharply focused subjects.
xs = np.arange(0, W + 8, 8, dtype=float)
ys = np.arange(0, H + 8, 8, dtype=float)
XX, YY = np.meshgrid(xs, ys)
R = 17 + 7 * XX / W + 5 * YY / H
G = 35 + 12 * XX / W + 6 * YY / H
B = 29 + 2 * XX / W - 8 * YY / H

glows = [
    (107, 103, 180, 160, (22, 39, 31)),
    (281, 53, 94, 134, (17, 29, 13)),
    (827, 109, 143, 111, (38, 51, 22)),
    (1010, 291, 101, 192, (21, 34, 10)),
    (168, 650, 132, 225, (16, 32, 7)),
    (86, 875, 121, 106, (38, 47, 11)),
    (315, 1005, 115, 103, (19, 32, 10)),
    (855, 873, 169, 190, (12, 21, 4)),
    (677, 269, 149, 92, (-8, -13, -5)),
    (382, 271, 158, 170, (-8, -12, -6)),
    (501, 785, 190, 149, (-7, -11, -5)),
]
for cx, cy, rx, ry, c in glows:
    f = np.exp(-1.8 * (((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2))
    R += c[0] * f
    G += c[1] * f
    B += c[2] * f

# Out-of-focus circular glints and distant leaves.
for cx, cy, rad, strength in [
    (112, 171, 53, 0.30), (207, 114, 31, 0.25),
    (771, 75, 51, 0.22), (915, 171, 68, 0.22),
    (89, 579, 47, 0.15), (166, 799, 71, 0.28),
    (948, 615, 53, 0.18), (344, 66, 36, 0.18)
]:
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    f = strength / (1 + np.exp(np.clip((d - rad) / 12, -40, 40)))
    R += 64 * f
    G += 75 * f
    B += 39 * f

f = np.exp(-((XX - (913 - .26 * YY)) / 45) ** 2) * np.exp(-((YY - 780) / 420) ** 2)
R += 7 * f
G += 20 * f
B += 3 * f
for iy, y in enumerate(ys):
    for ix in range(len(xs) - 1):
        color = (
            int(max(0, min(255, R[iy, ix]))),
            int(max(0, min(255, G[iy, ix]))),
            int(max(0, min(255, B[iy, ix])))
        )
        canvas.stroke([(xs[ix], y), (xs[ix + 1], y)], color, 11)

def limit(v):
    return int(max(0, min(255, v)))

def bezier(a, b, c, d, count=30):
    pts = []
    for i in range(count + 1):
        t = i / count
        u = 1 - t
        pts.append((u*u*u*a[0] + 3*u*u*t*b[0] + 3*u*t*t*c[0] + t*t*t*d[0],
                    u*u*u*a[1] + 3*u*u*t*b[1] + 3*u*t*t*c[1] + t*t*t*d[1]))
    return pts

def contour(start, segments):
    pts = [start]
    a = start
    for b, c, d in segments:
        pts.extend(bezier(a, b, c, d, 28)[1:])
        a = d
    return pts

def oval(cx, cy, rx, ry, angle=0, count=100):
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + rx*math.cos(t)*ca - ry*math.sin(t)*sa,
             cy + rx*math.cos(t)*sa + ry*math.sin(t)*ca)
            for t in [2*math.pi*i/count for i in range(count)]]

# The flower's stem, and a few narrow, sword-like daffodil leaves.
stem = contour((588, 718), [
    ((634, 769), (652, 897), (678, 1024)),
    ((689, 1037), (714, 1035), (708, 1006)),
    ((680, 875), (664, 757), (612, 710)),
    ((603, 705), (594, 708), (588, 718))
])
canvas.polygon(stem, (49, 82, 28))
stemclip = canvas.clip("stem", stem)
for k in range(15):
    xoff = k * 2.2
    pts = bezier((589+xoff, 714), (640+xoff, 787), (649+xoff, 907), (677+xoff, 1030), 70)
    shade = math.sin(math.pi * k / 16)
    canvas.stroke(pts, (limit(47+37*shade), limit(82+38*shade), limit(25+20*shade)),
                  3.5, clip=stemclip)
canvas.stroke(bezier((596, 733), (646, 818), (660, 942), (683, 1030), 60),
              (153, 169, 69), 2, .35, clip=stemclip)

leaf = contour((721, 1024), [
    ((764, 899), (886, 789), (988, 690)),
    ((922, 821), (814, 944), (760, 1024)),
    ((746, 1028), (731, 1027), (721, 1024))
])
canvas.polygon(leaf, (30, 63, 34))
lc = canvas.clip("right_leaf", leaf)
for i in range(13):
    canvas.stroke(bezier((722+i*3, 1030), (795+i*2, 911),
                         (907+i*.7, 779), (988, 690), 55),
                  (39+i*2, 78+i*3, 39+i), 3.2, .8, clip=lc)
canvas.stroke(bezier((743, 1024), (805, 913), (907, 790), (988, 690), 60),
              (122, 157, 75), 1.4, .65)

leaf2 = contour((629, 1024), [
    ((595, 960), (520, 910), (435, 858)),
    ((527, 884), (612, 941), (657, 1024)),
    ((648, 1030), (638, 1030), (629, 1024))
])
canvas.polygon(leaf2, (41, 76, 30))
canvas.stroke(bezier((645, 1024), (592, 947), (511, 897), (435, 858), 55),
              (101, 133, 50), 2.5, .7)

# Six softly folded, radiating petals.
def paint_petal(name, pts, base, tip, breadth, phase):
    cp = canvas.clip(name, pts)
    canvas.polygon(pts, (230, 177, 23))
    vx, vy = tip[0]-base[0], tip[1]-base[1]
    length = math.hypot(vx, vy)
    ux, uy = vx/length, vy/length
    nx, ny = -uy, ux
    minx = int(min(p[0] for p in pts))
    maxx = int(max(p[0] for p in pts))
    miny = int(min(p[1] for p in pts))
    maxy = int(max(p[1] for p in pts))
    for y in range(miny, maxy+4, 4):
        for x in range(minx, maxx+12, 12):
            dx, dy = x+6-base[0], y-base[1]
            t = (dx*ux+dy*uy)/length
            lateral = dx*nx+dy*ny
            ridge = 9*math.sin(t*5+phase)
            q = (lateral-ridge)/breadth
            light = (.73 + .22*math.cos(q*2.6)
                     - .39*math.exp(-max(0, t)*5)
                     + .08*t + .028*math.sin(lateral*.13+t*10+phase))
            light += .07*math.exp(-((q+.25)/.15)**2)
            light -= .10*math.exp(-((q-.48)/.12)**2)
            col = (limit(222+34*light),
                   limit(151+87*light),
                   limit(8+54*light))
            canvas.stroke([(x, y), (x+12, y)], col, 5.4, clip=cp)
    # Fine veins follow the growth of the petal, rather than its screen axes.
    for j in range(-13, 14):
        n = breadth*j/13
        line = []
        for k in range(38):
            t = .025+.98*k/37
            spread = math.sin(math.pi*min(.999, t))**.63
            lateral = n*spread + 5*math.sin(t*5+phase)*t
            line.append((base[0]+ux*length*t+nx*lateral,
                         base[1]+uy*length*t+ny*lateral))
        canvas.stroke(line, (160, 112, 11), .65, .13, clip=cp)
        canvas.stroke([(x-1.2*nx, y-1.2*ny) for x,y in line],
                      (255, 246, 134), .8, .22, clip=cp)
    canvas.stroke(pts+[pts[0]], (229, 172, 22), 1.1, .43)
    for i in range(85):
        t = random.uniform(.22, .97)
        n = random.uniform(-breadth, breadth)
        x = base[0]+ux*length*t+nx*n
        y = base[1]+uy*length*t+ny*n
        d = random.uniform(3, 11)
        canvas.stroke([(x,y), (x+ux*d,y+uy*d)],
                      (255, 245, 134), .65, random.uniform(.06,.16), clip=cp)

top_petal = contour((560, 699), [
    ((499, 634), (446, 536), (468, 466)),
    ((476, 437), (510, 422), (533, 406)),
    ((547, 412), (556, 434), (578, 446)),
    ((628, 480), (618, 573), (584, 683)),
    ((580, 701), (571, 706), (560, 699))
])
paint_petal("petal_top", top_petal, (566,692), (533,411), 80, .8)

upper_right = contour((557, 683), [
    ((593, 597), (687, 480), (773, 464)),
    ((801, 459), (819, 472), (839, 476)),
    ((845, 497), (845, 520), (825, 545)),
    ((765, 619), (661, 682), (585, 710)),
    ((570, 708), (561, 699), (557, 683))
])
paint_petal("petal_upper_right", upper_right, (568,691), (834,479), 87, 1.5)

left_petal = contour((576, 687), [
    ((487, 618), (388, 478), (298, 491)),
    ((274, 493), (262, 516), (246, 531)),
    ((262, 552), (262, 583), (294, 607)),
    ((358, 657), (464, 701), (552, 729)),
    ((572, 725), (584, 706), (576, 687))
])
paint_petal("petal_left", left_petal, (569,706), (250,532), 91, 2.3)

right_petal = contour((565, 687), [
    ((656, 653), (804, 650), (865, 699)),
    ((887, 716), (884, 735), (892, 748)),
    ((881, 768), (877, 794), (849, 808)),
    ((780, 838), (662, 781), (577, 724)),
    ((562, 714), (556, 700), (565, 687))
])
paint_petal("petal_right", right_petal, (572,705), (888,748), 92, .2)

bottom_petal = contour((555, 691), [
    ((622, 717), (703, 835), (685, 914)),
    ((681, 939), (642, 945), (620, 963)),
    ((597, 950), (572, 936), (559, 907)),
    ((524, 829), (520, 755), (539, 704)),
    ((544, 697), (548, 694), (555, 691))
])
paint_petal("petal_bottom", bottom_petal, (552,703), (621,957), 87, 2.6)

bottom_left = contour((577, 686), [
    ((491, 698), (356, 749), (318, 814)),
    ((298, 843), (315, 874), (326, 898)),
    ((342, 902), (352, 918), (378, 916)),
    ((459, 914), (538, 804), (594, 723)),
    ((598, 706), (591, 692), (577, 686))
])
paint_petal("petal_bottom_left", bottom_left, (582,705), (330,891), 100, 1.1)

# The corona throws a warm, delicate shadow across the petals.
canvas.ellipse(574, 736, 100, 49, (131, 91, 6), .17)
canvas.ellipse(592, 753, 72, 28, (150, 101, 7), .11)

tube = contour((423, 671), [
    ((442, 723), (526, 777), (590, 783)),
    ((620, 787), (647, 765), (636, 728)),
    ((639, 696), (655, 650), (653, 621)),
    ((579, 607), (479, 622), (423, 671))
])
canvas.polygon(tube, (239, 169, 9))
tc = canvas.clip("corona_tube", tube)
for y in range(611, 788, 3):
    for x in range(418, 660, 10):
        u = (x-421)/235
        v = (y-620)/170
        light = .85-.35*u-.17*v+.12*math.sin(u*37+v*7)
        canvas.stroke([(x,y),(x+10,y)],
                      (limit(237+21*light), limit(131+83*light), limit(2+18*light)),
                      4.3, clip=tc)
for i in range(16):
    x = 427+i*14.5
    line = bezier((x,650-.16*(x-530)),
                  (x+5,707), (573+(x-530)*.36,754), (599+(x-530)*.14,781), 45)
    canvas.stroke(line, (178,110,4), 1.6, .22, clip=tc)
    canvas.stroke([(a-2,b) for a,b in line], (255,230,71), 2.3, .28, clip=tc)

# Scalloped, tilted mouth of the trumpet.
cupx, cupy = 535, 645
rot = -.255
ca, sa = math.cos(rot), math.sin(rot)
def cup_point(t, rx, ry, scallop=0):
    ripple = 1 + scallop*(.65*math.sin(13*t+.5)+.35*math.sin(21*t+1.1))
    u, v = rx*math.cos(t)*ripple, ry*math.sin(t)*ripple
    return (cupx+u*ca-v*sa, cupy+u*sa+v*ca)

outer = [cup_point(2*math.pi*i/180, 120, 85, .043) for i in range(180)]
inner = [cup_point(2*math.pi*i/180, 96, 64, .035) for i in range(180)]
canvas.polygon(outer, (255, 202, 26))
canvas.polygon(inner, (209, 121, 3))
ic = canvas.clip("cup_inside", inner)
for y in range(559, 731, 3):
    for x in range(410, 665, 9):
        dx,dy=x+4-cupx,y-cupy
        u=(dx*ca+dy*sa)/96
        v=(-dx*sa+dy*ca)/64
        radius=math.sqrt(u*u+v*v)
        dark=math.exp(-(((u-.22)/.64)**2+((v-.22)/.67)**2))
        light=.30+.56*min(1,radius)-.27*dark-.14*v
        canvas.stroke([(x,y),(x+9,y)],
                      (limit(176+78*light),limit(83+99*light),limit(1+13*light)),
                      4.2,clip=ic)
for i in range(38):
    t=2*math.pi*i/38
    edge=cup_point(t,96,64,.03)
    line=bezier(edge,
                (cupx+(edge[0]-cupx)*.72,cupy+(edge[1]-cupy)*.70),
                (552+(edge[0]-cupx)*.23,661+(edge[1]-cupy)*.20),
                (554,663),30)
    canvas.stroke(line,(255,183,14),.85,.22,clip=ic)

ringclip=canvas.clip("ruffled_lip",outer,holes=[inner])
for y in range(548,740,3):
    for x in range(406,669,10):
        dx,dy=x-cupx,y-cupy
        u=dx*ca+dy*sa
        v=-dx*sa+dy*ca
        angle=math.atan2(v/85,u/120)
        light=.78+.10*math.sin(angle*13+.6)-.10*u/120+.08*v/85
        canvas.stroke([(x,y),(x+10,y)],
                      (255,limit(173+67*light),limit(15+66*light)),
                      4.4,clip=ringclip)
canvas.stroke(outer+[outer[0]],(255,236,104),2.1,.85)
canvas.stroke(inner+[inner[0]],(207,132,4),1.1,.63)
for i in range(24):
    t=2*math.pi*i/24
    p1=cup_point(t,99,67,.03)
    p2=cup_point(t+.018,116,81,.04)
    canvas.stroke([p1,p2],(244,157,8),1,.32,clip=ringclip)

# Small pollen-bearing structures disappear into the golden throat.
for x,y,ex,ey in [
    (550,667,522,641),(553,669,537,631),(555,667,547,642),
    (554,668,530,656),(554,669,552,649)
]:
    canvas.stroke([(x,y),((x+ex)/2-2,(y+ey)/2),(ex,ey)],(246,192,40),2.5,.85)
    canvas.ellipse(ex,ey,4.6,3.1,(250,194,28))
    canvas.ellipse(ex-1,ey-1,2.6,1.1,(255,228,84),.8)

# Tiny droplets catch the same upper-left light as the petals.
for x,y,r in [(369,840,5.4),(389,815,3.4),(410,829,2.4),(757,745,3.2)]:
    canvas.ellipse(x+1,y+1,r+1,r*.72,(159,120,11),.28)
    canvas.ellipse(x,y,r,r*.76,(251,221,76),.65)
    canvas.stroke([(x-r*.55,y+r*.17),(x-r*.25,y+r*.47),(x+r*.38,y+r*.35)],
                  (255,247,161),1,.75)
    canvas.ellipse(x-r*.28,y-r*.28,r*.24,r*.18,(255,255,218),.95)

# Four transparent, individually veined wings.
def wing(name, root, tip, breadth, leading, seed):
    rr=random.Random(seed)
    vx,vy=tip[0]-root[0],tip[1]-root[1]
    length=math.hypot(vx,vy)
    nx,ny=-vy/length,vx/length
    def width_at(t):
        return 2.1*(1-t)+breadth*max(0,math.sin(math.pi*t))**.64*(.79+.21*t)
    def point(t,s):
        bend=8*math.sin(math.pi*t)
        w=width_at(t)
        return (root[0]+vx*t+nx*(bend+s*w),
                root[1]+vy*t+ny*(bend+s*w))
    outline=[point(i/100,1) for i in range(101)]
    outline += [point(i/100,-1) for i in range(100,-1,-1)]
    cp=canvas.clip(name,outline)
    canvas.polygon(outline,(175,207,205),.16)
    # Small changes of membrane reflectance give the wings a glassy appearance.
    for j in range(15):
        s=-.94+1.88*j/14
        line=[point(.015+.978*i/65,s) for i in range(66)]
        opacity=.018+.032*(.5+.5*math.sin(j*.75))
        canvas.stroke(line,(222,239,225),4.2,opacity,clip=cp)
    for t0,t1,s,c,op in [
        (.15,.86,-.35,(177,220,232),.15),
        (.29,.92,.30,(231,229,185),.11),
        (.49,.90,.68,(203,231,234),.12)
    ]:
        canvas.stroke([point(t0+(t1-t0)*i/40,s+.035*math.sin(i*.12)) for i in range(41)],
                      c,2.2,op,clip=cp)
    # A restrained amber cast close to the hinge.
    basal=[point(0,-1),point(.18,-.88),point(.23,0),point(.15,.82),point(0,1)]
    canvas.polygon(basal,(158,142,85),.13)
    levels=[-1,-.76,-.49,-.20,.10,.39,.69,1]
    phases=[rr.uniform(0,6.3) for i in levels]
    def veinpoint(t,j):
        s=levels[j]
        if j not in (0,len(levels)-1):
            s+=.027*math.sin(t*27+phases[j])+.012*math.sin(t*61+j)
        return point(t,s)
    # Longitudinal veins are stronger than the delicate cross-veins.
    for j in range(len(levels)):
        line=[veinpoint(.012+.974*i/94,j) for i in range(95)]
        canvas.stroke(line,(44,66,59),1.15 if j in (0,7) else .83,
                      .70 if j in (0,7) else .53)
        if j in (0,3,7):
            canvas.stroke([(x-.65,y-.7) for x,y in line],
                          (214,226,204),.65,.45)
    # Staggered little cells, with subtly irregular junctions.
    for j in range(len(levels)-1):
        t=.045+rr.uniform(0,.018)
        while t<.969:
            spacing=rr.uniform(.021,.038)
            t2=min(.984,t+rr.uniform(-.012,.014))
            a=veinpoint(t,j)
            b=veinpoint(t2,j+1)
            mx=(a[0]+b[0])/2+rr.uniform(-1.1,1.1)
            my=(a[1]+b[1])/2+rr.uniform(-1.1,1.1)
            canvas.stroke([a,(mx,my),b],(51,70,59),rr.uniform(.56,.85),.47)
            # Extra branching in the broad distal portion.
            if .37<t<.91 and j in (1,3,5) and rr.random()<.48:
                mid=point(t+spacing*.53,(levels[j]+levels[j+1])*.5)
                end=veinpoint(min(.98,t+spacing),j+1)
                canvas.stroke([(mx,my),mid,end],(59,77,64),.55,.36)
            t+=spacing
    # The leading-edge nodus and the dark pterostigma near the tip.
    node=point(.48,leading)
    innernode=point(.493,leading*.48)
    canvas.stroke([node,innernode],(67,78,56),1.35,.75)
    stigma=[point(.797,leading*.98),point(.850,leading*.98),
            point(.850,leading*.68),point(.797,leading*.68)]
    canvas.polygon(stigma,(62,67,49),.87)
    canvas.stroke([stigma[0],stigma[1]],(220,201,130),.85,.85)
    canvas.stroke([point(i/100,leading) for i in range(100)],
                  (213,224,199),.65,.65)
    # Sparing pinpricks of reflected daylight.
    for i in range(28):
        t=rr.uniform(.23,.94)
        s=rr.uniform(-.88,.88)
        a=point(t,s)
        b=point(min(.98,t+.009),s)
        canvas.stroke([a,b],(220,242,241),.65,rr.uniform(.12,.34))

# The far pair and the broader, lower pair overlap only at the thorax.
wing("left_forewing",(490,405),(78,224),37,1,71)
wing("right_forewing",(508,403),(865,174),37,-1,74)
wing("left_hindwing",(503,432),(77,477),48,1,81)
wing("right_hindwing",(519,432),(945,423),48,-1,86)

# Six fine, jointed legs grip the flower below the hovering thorax.
legs=[
    [(491,398),(447,432),(423,493),(447,550)],
    [(496,418),(438,462),(447,530),(463,568)],
    [(507,438),(467,487),(492,552),(519,588)],
    [(510,400),(548,430),(570,478),(554,529)],
    [(516,420),(573,462),(596,512),(583,553)],
    [(523,439),(588,480),(618,548),(589,590)]
]
# Faint contact shadows on the flower, not on the background.
for line in legs:
    a,b=line[-2],line[-1]
    if a[1]>490:
        canvas.stroke([(a[0]+5,a[1]+7),(b[0]+5,b[1]+7)],(112,98,27),4,.13)

for k,line in enumerate(legs):
    canvas.stroke(line,(17,31,30),3.6)
    canvas.stroke([(x-.8,y-.7) for x,y in line],(94,138,135),1.05,.9)
    for j in (1,2):
        x,y=line[j]
        canvas.ellipse(x,y,2.6,2.6,(21,40,38))
        canvas.ellipse(x-.6,y-.7,1.15,1.1,(116,160,147),.8)
    a,b=line[1],line[2]
    dx,dy=b[0]-a[0],b[1]-a[1]
    ll=math.hypot(dx,dy)
    nx,ny=-dy/ll,dx/ll
    for i in range(1,6):
        t=i/7
        x,y=a[0]+dx*t,a[1]+dy*t
        side=-1 if k<3 else 1
        canvas.stroke([(x,y),(x+nx*side*3.8-dx/ll*2,y+ny*side*3.8-dy/ll*2)],
                      (23,39,35),.85,.9)
    x,y=line[-1]
    canvas.stroke([(x,y),(x-3,y+3),(x-6,y+1)],(22,38,31),1.3)
    canvas.stroke([(x,y),(x+2,y+4),(x+4,y+2)],(24,39,31),1.1)

# A blue, subtly curved and tapering ten-segment abdomen.
def abdomen_center(t):
    return (515+88*t+6*math.sin(math.pi*t),444+285*t)

def abdomen_frame(t):
    dx=88+6*math.pi*math.cos(math.pi*t)
    dy=285
    ll=math.hypot(dx,dy)
    return (-dy/ll,dx/ll)

def abdomen_radius(t):
    return 3.6+13.4*(1-t)**.72

def abpoint(t,s):
    x,y=abdomen_center(t)
    nx,ny=abdomen_frame(t)
    r=abdomen_radius(t)
    return (x+nx*r*s,y+ny*r*s)

aboutline=[abpoint(i/150,-1) for i in range(151)]
aboutline += [abpoint(i/150,1) for i in range(150,-1,-1)]
canvas.polygon(aboutline,(9,39,49))
bounds=[0,.068,.185,.302,.419,.535,.648,.751,.842,.922,1]
for i in range(200):
    t=(i+.5)/200
    seg=0
    for j in range(len(bounds)-1):
        if bounds[j]<=t<=bounds[j+1]:
            seg=j
            break
    f=(t-bounds[seg])/(bounds[seg+1]-bounds[seg])
    band=1
    if f>.87:
        band=.33+.22*math.sin((1-f)/.13*math.pi*.5)
    if f<.035:
        band=.50
    for j in range(15):
        s=-1+2*j/15
        s2=-1+2*(j+1)/15
        mid=(s+s2)/2
        # On this curve, the positive side catches the upper-left light.
        shine=max(0,1-mid*mid)**.6
        light=.33+.61*shine+.16*mid
        col=(limit((13+65*light)*band),
             limit((70+117*light)*band),
             limit((98+139*light)*band))
        canvas.stroke([abpoint(t,s),abpoint(t,s2)],col,2.25)
# Thin joint rims and dark, pointed dorsal markings.
for j in range(1,len(bounds)-1):
    t=bounds[j]
    canvas.stroke([abpoint(t,s) for s in [-1,-.7,-.4,0,.4,.7,1]],
                  (12,44,53),1.3,.95)
    canvas.stroke([abpoint(max(0,t-.007),s) for s in [.05,.3,.6,.85]],
                  (138,216,234),.85,.78)
for j in range(1,9):
    a,b=bounds[j],bounds[j+1]
    pts=[abpoint(a+(b-a)*.49,-.18),
         abpoint(a+(b-a)*.87,-.64),
         abpoint(a+(b-a)*.94,.12)]
    canvas.polygon(pts,(8,47,64),.9)
    canvas.stroke([abpoint(a+(b-a)*.15,.57),abpoint(a+(b-a)*.72,.57)],
                  (133,220,242),1.25,.6)
for i in range(190):
    t=random.uniform(.02,.93)
    s=random.uniform(-.75,.82)
    p=abpoint(t,s)
    q=abpoint(min(.99,t+.0028),s+.01)
    canvas.stroke([p,q],(170,227,239),random.uniform(.4,.9),random.uniform(.08,.25))

tail=abdomen_center(1)
canvas.stroke([(tail[0]-2,tail[1]-1),(tail[0]-1,tail[1]+8),(tail[0]+1,tail[1]+11)],
              (13,36,40),2.7)
canvas.stroke([(tail[0]+3,tail[1]-1),(tail[0]+7,tail[1]+6),(tail[0]+7,tail[1]+9)],
              (13,35,39),2.3)
canvas.stroke([(tail[0]-2,tail[1]),(tail[0]-1,tail[1]+6)],(98,163,176),.8)

# Thorax: a rounded, pruinose blue shell with darker muscular side plates.
AX,AY=.302,.953
PX,PY=.953,-.302
def local(cx,cy,u,v):
    return (cx+PX*u+AX*v,cy+PY*u+AY*v)

thorax_outline=[local(500,414,27*math.cos(2*math.pi*i/120),
                       39*math.sin(2*math.pi*i/120)) for i in range(120)]
canvas.polygon(thorax_outline,(11,40,49))
thclip=canvas.clip("thorax",thorax_outline)
for v in range(-38,39,2):
    half=26*math.sqrt(max(0,1-(v/39)**2))
    if half<.1:
        continue
    for j in range(15):
        u1=-half+2*half*j/15
        u2=-half+2*half*(j+1)/15
        u=(u1+u2)/2
        lighting=.35+.60*math.sqrt(max(0,1-(u/27)**2))-.22*u/27-.1*v/39
        grain=2*math.sin(v*.5+u*.31)
        color=(limit(13+41*lighting+grain),
               limit(69+104*lighting+grain),
               limit(91+130*lighting+grain))
        canvas.stroke([local(500,414,u1,v),local(500,414,u2,v)],color,3,clip=thclip)
# Curving dark sutures and the blue shoulder stripes.
for side in (-1,1):
    pts=[local(500,414,side*(16+3*math.sin((v+25)/50*math.pi)),v)
         for v in range(-28,32,2)]
    canvas.stroke(pts,(10,46,59),4.1,.95,clip=thclip)
    pts=[local(500,414,side*(19+2*math.sin((v+25)/50*math.pi)),v)
         for v in range(-25,28,2)]
    canvas.stroke(pts,(71,177,214) if side<0 else (31,127,167),2.8,.9,clip=thclip)
canvas.stroke([local(500,414,-4+2*math.sin(v*.05),v) for v in range(-31,31)],
              (119,210,234),3,.52,clip=thclip)
canvas.stroke([local(500,414,5,v) for v in range(-32,34)],
              (24,88,115),1.2,.6,clip=thclip)
for i in range(250):
    u=random.uniform(-25,25)
    v=random.uniform(-37,37)
    if (u/26)**2+(v/38)**2<1:
        p=local(500,414,u,v)
        q=local(500,414,u+.3,v+random.uniform(.5,1.7))
        canvas.stroke([p,q],(154,222,236),random.uniform(.45,.85),
                      random.uniform(.09,.32),clip=thclip)

# Small shiny wing hinges sit on top of the wing roots.
for x,y,ang in [(483,402,-.5),(515,396,.5),(495,430,-.5),(526,423,.5)]:
    pts=oval(x,y,5.7,9.2,ang,40)
    canvas.polygon(pts,(14,51,59))
    canvas.stroke([(x-2,y-5),(x-3,y),(x-1,y+4)],(125,198,205),1.4,.85)

# Short pale hairs are visible along the lit edge of the thorax.
for i in range(43):
    t=random.uniform(math.pi*.55,math.pi*1.55)
    u,v=27*math.cos(t),38*math.sin(t)
    p=local(500,414,u,v)
    q=local(500,414,u*1.10,v*1.04)
    canvas.stroke([p,q],(193,213,189),.55,.55)

# Neck, occiput, and two large finely faceted blue-green compound eyes.
canvas.polygon(oval(487,383,15,10,-.30,60),(13,37,40))
canvas.stroke([(475,381),(486,386),(496,377)],(92,155,163),1.4,.8)
canvas.polygon(oval(478,363,30,23,-.29,90),(12,42,45))

def paint_eye(name,cx,cy,rx,ry,phase):
    outline=[local(cx,cy,rx*math.cos(2*math.pi*i/110),
                   ry*math.sin(2*math.pi*i/110)) for i in range(110)]
    cp=canvas.clip(name,outline)
    canvas.polygon(outline,(12,61,70))
    for v in range(-int(ry),int(ry)+1,2):
        half=rx*math.sqrt(max(0,1-(v/ry)**2))
        if half<.1:
            continue
        for j in range(13):
            u=-half+2*half*j/13
            u2=-half+2*half*(j+1)/13
            um=(u+u2)/2
            r2=(um/rx)**2+(v/ry)**2
            dome=math.sqrt(max(0,1-r2))
            shine=math.exp(-(((um+rx*.30)/(rx*.62))**2+
                             ((v+ry*.35)/(ry*.58))**2))
            lower=max(0,v/ry)
            color=(limit(12+31*dome+66*shine),
                   limit(67+73*dome+61*shine-28*lower+phase),
                   limit(78+93*dome+59*shine-19*lower))
            canvas.stroke([local(cx,cy,u,v),local(cx,cy,u2,v)],color,2.9,clip=cp)
    # Hexagonal facet hints remain extremely fine at this magnification.
    for row in range(-10,11):
        v=row*2.3
        for col in range(-10,11):
            u=col*2.65+(row%2)*1.325
            if (u/rx)**2+(v/ry)**2<.91:
                pts=[local(cx,cy,u+.98*math.cos(k*math.pi/3),
                           v+.98*math.sin(k*math.pi/3)) for k in range(7)]
                canvas.stroke(pts,(11,75,90),.45,.23,clip=cp)
                if random.random()<.28:
                    canvas.stroke([local(cx,cy,u-.6,v-.5),local(cx,cy,u+.3,v-.5)],
                                  (158,231,231),.5,.23,clip=cp)
    arc=[local(cx,cy,-rx*.35+rx*.27*math.cos(t),
               -ry*.39+ry*.14*math.sin(t))
         for t in [math.pi*.9+i*.08 for i in range(22)]]
    canvas.stroke(arc,(185,239,233),1.5,.65,clip=cp)
    canvas.stroke(outline+[outline[0]],(13,48,53),.85,.8)

paint_eye("left_compound_eye",463,359,19.8,24.3,8)
paint_eye("right_compound_eye",491,350,20.1,24.1,-2)

# Dark central seam, forehead, three ocelli, and very short antennae.
canvas.stroke([(471,338),(476,349),(479,362),(484,372)],(12,45,48),1.9,.95)
forehead=[(452,340),(455,332),(465,327),(477,329),(483,337),
          (473,344),(462,346)]
canvas.polygon(forehead,(17,53,59))
canvas.stroke([(455,335),(465,331),(476,333)],(106,184,190),1.9,.85)
for x,y,r in [(461,335,2),(470,332,2.2),(474,339,1.8)]:
    canvas.ellipse(x,y,r+1,r+1,(7,28,33))
    canvas.ellipse(x-.5,y-.5,r*.6,r*.55,(169,224,217),.9)
canvas.stroke([(457,334),(451,326),(451,320)],(18,39,36),1.5)
canvas.stroke([(474,329),(475,321),(473,316)],(18,39,36),1.4)
canvas.stroke([(451,322),(451,320)],(153,184,161),.7,.75)
canvas.stroke([(475,322),(473,317)],(146,179,156),.65,.7)
