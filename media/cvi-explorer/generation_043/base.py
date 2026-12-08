random.seed(27)

# An impasto palette: smoked teal, warm rice, lacquered seaweed and salmon.
def col(c):
    return tuple(max(0, min(255, int(v))) for v in c)

def mix(a, b, t):
    return tuple(a[i] * (1-t) + b[i] * t for i in range(3))

def line(p, c, w=1, a=1, clip=None):
    canvas.stroke(p, col(c), width=w, opacity=a, clip=clip)

def poly(p, c, a=1):
    canvas.polygon(p, col(c), opacity=a)

clip_number = [0]
def region(p):
    clip_number[0] += 1
    return canvas.clip("paint_%d" % clip_number[0], p)

def bounds(p):
    return min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)

def inside(x, y, p):
    odd = False
    j = len(p)-1
    for i in range(len(p)):
        xi, yi = p[i]
        xj, yj = p[j]
        if (yi > y) != (yj > y):
            if x < (xj-xi)*(y-yi)/(yj-yi)+xi:
                odd = not odd
        j = i
    return odd

def oval_points(cx, cy, rx, ry, angle=0, n=60):
    ca, sa = math.cos(angle), math.sin(angle)
    result = []
    for i in range(n):
        t = i*2*math.pi/n
        u, v = rx*math.cos(t), ry*math.sin(t)
        result.append((cx+u*ca-v*sa, cy+u*sa+v*ca))
    return result

def dab_texture(p, base, count=160, size=12, direction=-0.4):
    cl = region(p)
    x0,y0,x1,y1 = bounds(p)
    for i in range(count):
        x, y = random.uniform(x0,x1), random.uniform(y0,y1)
        length = random.uniform(3,size)
        ang = direction + random.uniform(-0.5,0.5)
        d = random.uniform(-23,23)
        c = (base[0]+d, base[1]+d*.84, base[2]+d*.64)
        line([(x,y),(x+math.cos(ang)*length,y+math.sin(ang)*length)],
             c, random.uniform(1.2,5.4), random.uniform(.22,.64), cl)
    return cl

def rice_grain(x, y, length, ang, shade=1, clip=None):
    dx, dy = math.cos(ang)*length*.5, math.sin(ang)*length*.5
    w = random.uniform(2.4,4.4)
    line([(x-dx,y-dy+1.0),(x,y+1.7),(x+dx,y+dy+1.0)],
         (112*shade,113*shade,87*shade),w+1,.65,clip)
    cream = (min(255,243*shade),min(255,235*shade),min(255,198*shade))
    line([(x-dx,y-dy),(x,y-.5),(x+dx,y+dy)],cream,w,1,clip)
    if random.random() < .74:
        line([(x-dx*.65-.4,y-dy*.65-.7),(x+dx*.45-.4,y+dy*.45-.7)],
             (min(255,262*shade),min(255,253*shade),min(255,222*shade)),
             max(1,w*.38),.85,clip)

def rice(p, count=170, shade=1):
    base = (184*shade,183*shade,149*shade)
    poly(p,base)
    cl = region(p)
    x0,y0,x1,y1 = bounds(p)
    for i in range(count):
        for trial in range(7):
            x,y = random.uniform(x0,x1),random.uniform(y0,y1)
            if inside(x,y,p):
                break
        else:
            continue
        light = shade*(.96 + .15*(1-(x-x0)/max(1,x1-x0)) - .12*(y-y0)/max(1,y1-y0))
        rice_grain(x,y,random.uniform(4.5,9.3),random.uniform(-math.pi,math.pi),light,cl)
    return cl

def nori(p, base=(25,40,32), count=210):
    poly(p,base)
    cl = region(p)
    x0,y0,x1,y1 = bounds(p)
    for i in range(count):
        x,y = random.uniform(x0,x1),random.uniform(y0,y1)
        ll = random.uniform(3,17)
        bright = random.uniform(-10,23)
        if random.random()<.075:
            bright += 23
        c = (base[0]+bright*.70,base[1]+bright,base[2]+bright*.65)
        line([(x,y),(x+random.uniform(-3,3),y+ll*.43),
              (x+random.uniform(-4,4),y+ll)],c,random.uniform(.8,3.5),
             random.uniform(.3,.8),cl)
    return cl

def salmon(p, angle=0, base=(220,103,65), spacing=16, count=150):
    poly(p,base)
    cl = dab_texture(p,base,count,18,angle+.4)
    ca,sa=math.cos(angle),math.sin(angle)
    uv=[(x*ca+y*sa,-x*sa+y*ca) for x,y in p]
    u0,v0,u1,v1=bounds(uv)
    mid=(v0+v1)/2
    def xy(u,v):
        return (u*ca-v*sa,u*sa+v*ca)
    k=u0-(v1-v0)*.8-20
    while k<u1+(v1-v0)*.8+20:
        pts=[]
        for j in range(13):
            v=v0-8+(v1-v0+16)*j/12
            z=v-mid
            u=k+.46*z+.0017*z*z+2*math.sin(j*.35+k)
            pts.append(xy(u,v))
        line(pts,(165,67,45),5,.42,cl)
        shifted=[(x-1.1,y-.7) for x,y in pts]
        line(shifted,(255,202,157),random.uniform(2.5,4.6),.9,cl)
        line([(x-1,y-1) for x,y in shifted],(255,226,187),1,.6,cl)
        k += spacing*random.uniform(.86,1.12)
    return cl

def roe(cx,cy,r):
    canvas.ellipse(cx+.8,cy+1,r,r*.88,(90,40,22))
    canvas.ellipse(cx,cy,r*.86,r*.78,(219,103,35))
    canvas.ellipse(cx-r*.18,cy-r*.2,r*.52,r*.40,(247,153,55))
    line([(cx-r*.32,cy-r*.30),(cx-r*.08,cy-r*.40)],(255,219,133),max(1,r*.2),.9)

def wasabi(p):
    poly(p,(87,112,49))
    cl=dab_texture(p,(118,143,65),180,12,-.9)
    x0,y0,x1,y1=bounds(p)
    for i in range(35):
        x,y=random.uniform(x0,x1),random.uniform(y0,y1)
        line([(x,y+6),(x+3,y),(x+6,y+3)],(169,184,95),2,.58,cl)

def maki(cx,cy,rx,ry,angle=0,detail=270,variant=0):
    ca,sa=math.cos(angle),math.sin(angle)
    def mp(u,v):
        return (cx+u*rx*ca-v*ry*sa,cy+u*rx*sa+v*ry*ca)
    def shape(local,c):
        poly([mp(u,v) for u,v in local],c)
    back=oval_points(cx+10,cy+15,rx,ry,angle)
    nori(back,(18,32,27),100)
    edge=oval_points(cx,cy,rx,ry,angle)
    nori(edge,(27,42,31),120)
    poly(oval_points(cx,cy,rx*.88,ry*.88,angle),(188,185,149))
    for i in range(detail):
        a=random.uniform(0,math.pi*2)
        r=math.sqrt(random.uniform(.31,.75))
        u,v=math.cos(a)*r,math.sin(a)*r
        x,y=mp(u,v)
        brightness=1.02-.09*u-.085*v+random.uniform(-.045,.045)
        rice_grain(x,y,random.uniform(4,8.2)*max(.7,rx/78),
                   random.uniform(-3.14,3.14),brightness)
    poly(oval_points(cx,cy,rx*.54,ry*.54,angle),(49,66,35))
    # A packed, irregular cross section of salmon, tuna, egg, and avocado.
    shape([(-.49,-.18),(-.26,-.46),(.05,-.43),(.19,-.13),
           (.04,.17),(-.35,.12)],(237,120,73))
    for j in range(4):
        u=-.41+j*.12
        line([mp(u,-.26),mp(u+.10,-.08),mp(u+.12,.08)],
             (255,208,169),max(1.3,rx*.023),.95)
    shape([(-.39,.16),(-.07,.13),(.13,.31),(-.05,.49),
           (-.35,.36)],(153,49,42))
    line([mp(-.32,.20),mp(-.13,.23),mp(.02,.34)],
         (222,111,86),max(1.8,rx*.035),.8)
    shape([(.00,.31),(.24,.12),(.45,.19),(.32,.43),(.06,.50)],(222,181,74))
    line([mp(.08,.38),mp(.29,.29)],(255,224,139),max(2,rx*.045),.9)
    av=[]
    for j in range(15):
        t=-1.38+j*2.65/14
        av.append((.52*math.cos(t),.52*math.sin(t)))
    for j in range(14,-1,-1):
        t=-1.38+j*2.65/14
        av.append((.32*math.cos(t),.32*math.sin(t)))
    shape(av,(139,164,70))
    line([mp(.19,-.42),mp(.36,-.23),mp(.40,.02),mp(.30,.29)],
         (203,211,119),max(2,rx*.055),.9)
    cx2,cy2=mp(.12,-.16)
    poly(oval_points(cx2,cy2,rx*.16,ry*.19,angle),(44,91,48))
    poly(oval_points(cx2-1,cy2-1,rx*.11,ry*.14,angle),(164,192,111))
    for j in range(5):
        t=j*math.pi*2/5
        px,py=mp(.12+.057*math.cos(t),-.16+.075*math.sin(t))
        line([(px,py),(px+1.4,py+1.8)],(232,226,166),1.6)
    # Broken, glossy seaweed rim.
    for i in range(38):
        a=random.uniform(0,2*math.pi)
        rr=random.uniform(.91,.99)
        x,y=mp(rr*math.cos(a),rr*math.sin(a))
        xx,yy=mp(rr*math.cos(a+.055),rr*math.sin(a+.055))
        c=(91,112,67) if math.sin(a)+math.cos(a)<0 else (47,67,47)
        line([(x,y),(xx,yy)],c,random.uniform(1,2.7),.8)
    line([mp(-.72,-.66),mp(-.48,-.82),mp(-.19,-.92)],
         (204,194,132),2,.65)

# Background: broad, interlocking oil-brush marks.
poly([(0,0),(W,0),(W,H),(0,H)],(20,36,40))
def sky_color(x,y):
    halo=math.exp(-(((x-431)/370)**2+((y-329)/390)**2))
    gold=math.exp(-(((x-290)/236)**2+((y-215)/290)**2))
    fog=math.exp(-((y-719)/200)**2)
    edge=max(0,1-abs(x-512)/650)
    return (20+55*halo+27*gold+8*fog,
            38+48*halo+15*gold+13*fog,
            43+24*halo-4*gold+13*fog+3*edge)

for y in range(0,H,5):
    c=sky_color(850,y)
    line([(0,y),(W,y)],c,7)
for i in range(6800):
    x,y=random.uniform(-20,1040),random.uniform(-20,1040)
    c=sky_color(x,y)
    d=random.uniform(-9,9)
    c=(c[0]+d,c[1]+d,c[2]+d*.8)
    ll=random.uniform(12,61)
    ang=random.uniform(-.45,.35)
    line([(x,y),(x+ll*math.cos(ang),y+ll*math.sin(ang))],
         c,random.uniform(6,23),random.uniform(.35,.87))

# Pale smoke rising between the enormous figure and the distant street.
for i in range(370):
    side=random.choice([-1,1])
    y=random.uniform(190,835)
    x=510+side*(170+82*math.sin(y*.006))+random.gauss(0,65)
    ll=random.uniform(8,38)
    c=(125,136,117) if side<0 else (89,119,113)
    line([(x,y),(x-8,y-ll*.45),(x-4,y-ll)],c,
         random.uniform(3,12),random.uniform(.04,.15))

# Ground, laid with horizontal strokes and a few wet amber reflections.
ground=[(0,838),(1024,815),(1024,1024),(0,1024)]
poly(ground,(29,40,39))
gclip=region(ground)
for i in range(1500):
    x,y=random.uniform(0,1024),random.uniform(817,1024)
    t=(y-817)/207
    c=random.choice([(47,61,57),(62,65,52),(28,44,43),(79,73,53),(92,82,57)])
    line([(x,y),(x+random.uniform(5,50)*(0.4+t),y+random.uniform(-2,2))],
         c,random.uniform(1,5),random.uniform(.22,.7),gclip)
for i in range(100):
    x=random.choice([108,201,827,919])+random.gauss(0,20)
    y=random.uniform(877,1015)
    line([(x,y),(x+random.uniform(4,31),y)],(160,111,52),
         random.uniform(1,3),random.uniform(.1,.4))
for x in [-400,-50,180,410,665,880,1220,1600]:
    line([(510,810),(x,1024)],(92,91,69),1.5,.17)

# Small, painterly architecture provides the scale of the colossus.
for i in range(24):
    x=i*49+random.uniform(-10,12)
    y=random.uniform(713,804)
    ww=random.uniform(28,65)
    poly([(x,y),(x+ww,y-5),(x+ww,868),(x,868)],(35,53,52))
    for j in range(random.randint(1,4)):
        xx=x+random.uniform(5,max(6,ww-7))
        yy=random.uniform(y+10,850)
        line([(xx,yy),(xx+3,yy)],(159,128,67),3,.6)

def house(x,y,w,h,lit=True):
    wall=[(x,y),(x+w,y+3),(x+w,y+h),(x,y+h)]
    poly(wall,(44,53,46))
    dab_texture(wall,(53,57,46),65,12,1.5)
    for k in range(1,5):
        xx=x+w*k/5
        line([(xx,y+7),(xx,y+h)],(23,37,35),3,.85)
    line([(x,y+h*.49),(x+w,y+h*.49)],(24,37,32),4)
    roof=[(x-13,y+8),(x+3,y-7),(x+w*.48,y-32),
          (x+w-4,y-9),(x+w+15,y+7),(x+w+5,y+13),
          (x+w*.49,y-7),(x-8,y+15)]
    poly(roof,(23,40,41))
    line([(x-12,y+8),(x+w*.48,y-17),(x+w+14,y+7)],
         (78,93,81),3,.7)
    for j in range(13):
        xx=x-4+j*(w+8)/12
        yy=y-16*(1-abs((xx-x)/w-.5)*2)
        line([(xx,yy),(xx+3,yy+7)],(66,82,75),1.2,.65)
    for floor in range(2):
        for j in range(3):
            xx=x+11+j*(w-18)/3
            yy=y+15+floor*h*.47
            ww=max(5,w*.13)
            if lit and random.random()<.78:
                poly([(xx,yy),(xx+ww,yy),(xx+ww,yy+h*.22),(xx,yy+h*.22)],
                     random.choice([(153,110,55),(191,139,66),(112,101,56)]))
                line([(xx+ww*.45,yy),(xx+ww*.45,yy+h*.22)],(41,45,34),2)
                line([(xx,yy+h*.11),(xx+ww,yy+h*.11)],(57,53,34),1.3)
    line([(x-3,y+h),(x+w+5,y+h)],(17,31,31),4)

house(-31,797,133,118)
house(107,827,96,96)
house(199,794,102,112,False)
house(746,812,91,105,False)
house(845,773,139,148)
house(977,824,90,95)
# A smaller high roof and utility lines.
poly([(841,771),(865,741),(906,721),(946,743),(981,776),
      (952,768),(907,745),(861,771)],(27,43,42))
line([(842,771),(907,734),(979,774)],(80,92,77),2.5,.7)
for px,py in [(132,664),(898,645)]:
    line([(px,py),(px+3,926)],(26,41,39),5)
    line([(px-22,py+39),(px+22,py+38)],(38,54,48),4)
    for dx in [-17,0,17]:
        line([(px+dx,py+29),(px+dx,py+43)],(68,83,69),2)
line([(0,698),(132,704),(315,745),(460,752)],(32,49,46),1.6,.7)
line([(898,685),(1010,714),(1040,713)],(28,44,42),1.8,.8)

# Ground contact and broken, heavy cast shadow.
canvas.ellipse(515,944,296,42,(17,28,27),.8)
for i in range(220):
    x=random.uniform(240,783)
    y=random.gauss(950,17)
    line([(x,y),(x+random.uniform(10,70),y)],(18,29,28),
         random.uniform(3,9),.45)

# Legs: seaweed cylinders, salmon armor, rice cuffs.
rice([(386,641),(459,644),(477,733),(450,777),(377,762),(368,700)],215,.86)
nori([(404,650),(455,650),(464,738),(447,771),(388,761),(385,700)],(27,40,29),240)
salmon([(395,666),(433,658),(450,730),(428,754),(386,741)],-.18,
       (211,99,62),14,100)
line([(386,658),(378,705),(385,745)],(212,209,162),3,.75)

rice([(526,648),(590,629),(617,674),(637,747),(594,784),(538,766)],230,.78)
nori([(554,651),(593,644),(615,697),(628,754),(587,777),(552,741)],(20,37,29),230)
salmon([(535,662),(568,654),(596,735),(580,758),(546,743)],-.28,
       (190,83,54),15,110)
line([(531,661),(543,715),(550,749)],(206,196,147),3,.7)

# Shin blocks behind their circular knee mechanisms.
rice([(371,783),(446,787),(458,871),(431,911),(357,899),(350,863)],240,.94)
nori([(430,794),(453,806),(462,872),(436,905),(419,887)],(24,39,29),100)
salmon([(371,800),(417,797),(429,865),(407,889),(357,883)],-.09,
       (226,111,72),15,140)
nori([(354,851),(429,856),(432,875),(357,871)],(29,41,29),80)
line([(356,853),(403,856),(428,857)],(91,102,63),2,.8)

rice([(552,791),(621,781),(644,841),(660,894),(579,910),(559,863)],220,.81)
salmon([(560,805),(606,799),(629,865),(618,889),(574,892)],-.25,
       (205,96,60),15,130)
nori([(610,795),(632,807),(655,883),(635,903),(622,859)],(19,36,28),130)
nori([(568,857),(634,846),(641,865),(573,878)],(26,40,28),85)
line([(570,858),(626,850)],(103,113,68),2,.6)

maki(408,778,48,43,-.16,125,1)
maki(590,780,47,43,-.13,125,0)

# Enormous nigiri feet, with soft rice undersides and draped fish.
rice([(313,908),(357,888),(427,883),(458,915),(451,945),
      (410,953),(304,949),(296,935)],240,.94)
nori([(413,904),(449,914),(455,939),(419,950),(399,943)],(27,40,28),90)
salmon([(303,912),(358,886),(420,886),(448,909),(428,925),
        (356,931),(299,932)],.10,(226,107,67),18,140)
line([(303,913),(358,890),(416,890)],(255,193,139),3,.8)
nori([(374,891),(396,888),(410,924),(407,950),(385,951),(389,927)],
     (23,38,29),105)

rice([(576,900),(641,880),(680,893),(720,924),(718,946),
      (677,956),(577,953),(567,934)],250,.88)
salmon([(573,906),(628,883),(666,891),(713,921),(711,936),
        (657,938),(575,929)],-.18,(206,96,60),18,145)
nori([(618,890),(642,887),(671,934),(666,954),(643,955),(646,934)],
     (21,37,28),105)
line([(580,905),(625,889),(660,895)],(251,181,120),3,.8)

# Pelvis: compact sushi blocks separated by a dark mechanical waist.
nori([(405,584),(563,580),(600,628),(572,674),(514,682),
      (481,655),(429,672),(387,637)],(22,35,27),300)
rice([(403,594),(554,590),(577,613),(555,639),(411,636),(394,618)],210,.90)
nori([(412,605),(558,602),(567,622),(552,635),(411,631)],(25,38,28),140)
salmon([(467,610),(508,607),(519,637),(493,652),(467,639)],.05,
       (197,81,48),13,65)
for x,y in [(424,614),(443,614),(536,612),(554,614)]:
    roe(x,y,5)

# Left arm, hanging in a massive articulated sushi fist.
rice([(283,390),(336,408),(317,474),(290,528),(240,510),(249,454)],205,.90)
nori([(287,407),(328,416),(307,481),(280,519),(247,505),(263,449)],
     (25,39,29),240)
line([(264,447),(254,477),(252,496)],(122,133,84),3,.6)
rice([(243,495),(285,508),(292,537),(270,560),(234,544),(229,519)],110,.88)
wasabi([(246,509),(273,512),(284,532),(269,550),(245,545),(237,530)])
nori([(241,540),(275,548),(282,567),(244,575),(230,556)],(28,40,29),80)

rice([(240,550),(282,548),(312,607),(327,655),(309,683),
      (267,673),(244,617),(226,577)],230,.94)
salmon([(231,562),(267,552),(289,598),(306,650),(281,667),
        (257,622),(238,593)],-.30,(225,108,66),15,160)
nori([(282,559),(296,579),(320,635),(318,662),(305,677),
      (293,646),(274,590)],(25,38,28),150)
nori([(251,611),(302,596),(310,618),(258,635)],(29,42,29),100)
line([(253,612),(299,600)],(131,138,87),2.2,.7)
rice([(271,664),(313,657),(330,680),(323,701),(285,705),(268,689)],115,.91)
nori([(279,682),(320,676),(332,698),(327,729),(282,731),(264,707)],
     (22,35,27),130)
# Three squared, rice-covered digits, with dark joints.
for j in range(3):
    x=275+j*18
    yy=700+abs(j-1)*3
    rice([(x,yy),(x+15,yy-3),(x+20,yy+14),(x+17,yy+35),
          (x+3,yy+36),(x-3,yy+17)],42,.88)
    nori([(x,yy+15),(x+19,yy+13),(x+18,yy+20),(x+1,yy+22)],
         (28,40,29),18)
rice([(261,683),(278,678),(289,694),(284,715),(271,716),(257,700)],50,.95)

# Right arm is bent upward, ready to use the chopsticks.
rice([(636,384),(685,383),(711,442),(734,481),(716,508),
      (673,504),(655,460),(629,419)],220,.82)
nori([(658,402),(692,405),(708,443),(726,481),(708,501),
      (681,493),(663,451)],(20,36,27),210)
salmon([(638,407),(657,400),(679,449),(690,483),(670,477),
        (651,444)],-.35,(189,84,53),13,90)
rice([(684,465),(719,465),(740,488),(729,515),(697,526),(677,503)],110,.85)
wasabi([(696,480),(719,478),(730,493),(720,513),(698,514),(685,499)])
nori([(712,481),(734,467),(753,482),(734,506),(721,509)],(21,36,27),80)

rice([(717,478),(748,443),(776,411),(803,417),(819,445),
      (787,478),(753,507),(728,511)],190,.89)
nori([(744,475),(788,430),(807,435),(815,452),(774,492),
      (746,511),(728,500)],(22,37,28),160)
salmon([(719,479),(748,447),(777,420),(793,425),(794,445),
        (763,473),(735,495)],.82,(224,111,69),14,130)
line([(722,476),(749,448),(773,426)],(255,198,145),3,.8)
nori([(747,446),(764,431),(791,461),(773,479)],(27,41,29),80)

# The torso is an enormous, richly packed maki assembly.
rice([(380,333),(470,320),(572,331),(613,359),(635,430),
      (620,548),(574,605),(474,626),(387,593),(352,511),
      (347,410)],390,.88)
nori([(575,344),(617,367),(644,437),(628,544),(579,599),
      (558,556),(580,447)],(19,35,27),320)
line([(617,380),(633,438),(620,517),(591,568)],(61,86,64),3,.65)
nori([(387,357),(469,340),(562,353),(593,413),(590,551),
      (548,594),(458,609),(386,568),(364,485),(365,405)],
     (27,41,30),460)
# Rice collar and the salmon shoulder-breast plates.
rice([(381,342),(435,325),(492,331),(481,363),(398,380),(371,367)],155,.99)
rice([(505,333),(561,337),(602,359),(613,384),(542,376),(517,361)],120,.89)
salmon([(373,354),(424,337),(465,343),(484,377),(447,403),
        (388,425),(365,403)],-.24,(234,118,73),17,190)
salmon([(510,345),(553,345),(591,363),(617,408),(601,434),
        (550,411),(520,383)],.20,(207,94,58),16,165)
line([(376,355),(424,341),(457,346)],(255,199,145),3,.8)
line([(513,347),(553,350),(588,367)],(245,172,115),2.5,.7)
nori([(476,351),(501,348),(520,393),(505,420),(483,409),(491,384)],
     (20,34,26),110)
# Low belly layers look like a stack of sushi rather than steel.
rice([(392,539),(455,554),(540,552),(585,529),(584,561),
      (546,585),(465,593),(401,574)],200,.88)
nori([(401,562),(465,578),(546,571),(578,551),(571,575),
      (541,594),(462,605),(411,587)],(26,38,27),180)
line([(406,565),(465,581),(537,575)],(139,145,97),2.2,.75)
salmon([(429,589),(479,597),(532,587),(533,605),(482,619),(439,609)],
       .05,(187,79,48),15,85)

# Oversized cut sushi roll chest, the visual "reactor" of the robot.
maki(484,469,91,86,-.07,440,1)
# Roe studs and small crinkled nori tabs echo mechanical fasteners.
for x,y,r in [(382,438,6),(388,466,5),(398,496,6),
              (588,441,5),(588,472,6),(579,504,5)]:
    roe(x,y,r)
line([(423,542),(452,557),(481,562)],(238,217,164),3,.65)

# Shoulder rolls overlap the torso and the upper-arm joints.
maki(325,369,74,65,-.22,270,0)
maki(643,368,67,61,.20,230,1)
# A few salmon-roe clusters sit in the shoulder seams.
for x,y,r in [(365,319,6),(374,323,7),(382,328,5),(361,331,5),
              (604,322,5),(614,317,6),(624,321,5)]:
    roe(x,y,r)

# Neck: layered nori bearing, white rice flange, and a wasabi coupling.
nori([(455,283),(535,285),(551,326),(535,350),(472,350),(448,326)],
     (18,33,26),140)
rice([(450,302),(537,299),(551,318),(533,334),(461,333),(444,318)],110,.86)
nori([(455,315),(538,313),(543,327),(532,341),(464,338)],(23,37,27),90)
line([(460,319),(494,323),(535,318)],(111,129,78),3,.8)
wasabi([(473,324),(483,312),(493,322),(504,309),(515,325),
        (529,320),(532,340),(479,344)])

# Rice-block head, broad salmon helmet, and a seaweed robot face.
rice([(405,171),(552,163),(588,185),(606,249),(583,287),
      (544,310),(442,300),(405,275),(390,218)],330,.98)
nori([(573,184),(596,200),(604,249),(580,286),(552,302),
      (558,261)],(20,35,28),160)
line([(590,207),(597,247),(577,281)],(72,100,73),3,.65)
rice([(393,219),(412,215),(422,234),(417,263),(398,259),(387,241)],60,.98)
rice([(585,220),(604,221),(613,238),(604,257),(586,253)],55,.82)
roe(398,237,8)
roe(601,237,7)

face=[(420,204),(465,197),(548,202),(574,216),(574,262),
      (551,286),(462,285),(429,267)]
nori(face,(24,38,29),240)
# Folded nori planes on cheek and nose.
poly([(420,215),(439,224),(447,259),(463,282),(434,268)],(43,55,35))
poly([(549,214),(569,220),(569,259),(550,280),(543,258)],(17,31,26))
line([(425,211),(454,207),(476,207)],(114,126,79),2.2,.7)
poly([(493,222),(504,225),(517,253),(500,261),(487,249)],(50,67,43))
line([(495,225),(492,246),(502,250)],(118,136,77),2.6,.8)

# Angular eye sockets with luminous avocado-green eyes.
poly([(432,221),(479,225),(480,243),(444,241),(432,235)],(9,25,22))
poly([(516,225),(561,219),(558,237),(522,244),(516,240)],(9,25,22))
line([(439,229),(474,233)],(105,159,72),12,.32)
line([(524,233),(554,227)],(105,159,72),12,.3)
poly([(438,225),(474,230),(472,236),(443,234)],(219,230,132))
poly([(521,230),(555,224),(552,232),(524,237)],(203,221,116))
line([(444,226),(469,230)],(255,246,185),2,.95)
line([(526,231),(550,226)],(248,240,168),2,.9)
line([(458,229),(459,234)],(77,114,53),3)
line([(536,229),(537,234)],(70,108,49),3)
# Lower rice grille makes the expression unmistakably robotic.
poly([(454,261),(482,265),(526,264),(546,258),(538,277),
      (471,280),(456,274)],(10,25,22))
for j in range(6):
    xx=464+j*11
    yy=267+math.sin(j*.65)*1.2
    poly([(xx,yy),(xx+7,yy),(xx+7,yy+7),(xx+1,yy+7)],(194,199,150))
    line([(xx+1,yy),(xx+5,yy)],(247,235,186),1.5)
line([(463,284),(494,290),(532,285)],(128,146,93),2.5,.75)
rice([(444,283),(464,286),(484,295),(531,291),(549,282),
      (546,301),(521,310),(465,304)],100,.91)

# Thick salmon slab: shadowed front lip and marbled upper surface.
salmon([(389,159),(427,147),(582,150),(616,166),(609,193),
        (581,207),(482,194),(405,202),(387,184)],.10,
       (201,80,49),18,140)
line([(396,188),(436,188),(484,183),(532,191),(578,195),(603,185)],
     (255,174,124),4,.8)
salmon([(385,159),(428,119),(454,111),(559,121),(583,133),
        (617,163),(582,180),(523,173),(463,176),(405,179)],
       -.35,(238,127,82),18,250)
line([(389,159),(430,123),(455,115),(510,121)],(255,206,153),4,.85)
line([(408,176),(463,172),(524,170),(579,177)],(250,171,123),2.6,.8)
# Loose rice grains peek from beneath the nigiri helmet.
for i in range(29):
    x=402+i*6.7
    y=197+3*math.sin(i*.42)
    rice_grain(x,y,random.uniform(4,7),random.uniform(-.3,.5),
               .96 if x<520 else .82)

# Palm behind the chopsticks.
rice([(770,411),(796,397),(827,409),(848,435),(841,458),
      (812,474),(780,460),(762,437)],160,.92)
nori([(778,414),(800,405),(824,416),(841,439),(829,458),
      (807,468),(782,450)],(25,39,28),130)
line([(774,418),(771,436),(786,453)],(218,216,166),3,.7)

# Two long, tapered wooden chopsticks. Their warm edges catch the key light.
def chopstick(bottom, top, wb, wt):
    bx,by=bottom
    tx,ty=top
    dx,dy=tx-bx,ty-by
    ll=math.hypot(dx,dy)
    nx,ny=-dy/ll,dx/ll
    p=[(bx-nx*wb/2,by-ny*wb/2),(tx-nx*wt/2,ty-ny*wt/2),
       (tx+nx*wt/2,ty+ny*wt/2),(bx+nx*wb/2,by+ny*wb/2)]
    poly([(x+3,y+3) for x,y in p],(18,30,27),.6)
    poly(p,(151,94,43))
    inner=[(bx-nx*wb*.34,by-ny*wb*.34),
           (tx-nx*wt*.34,ty-ny*wt*.34),
           (tx+nx*wt*.13,ty+ny*wt*.13),
           (bx+nx*wb*.13,by+ny*wb*.13)]
    poly(inner,(218,169,88))
    line([(bx-nx*wb*.32,by-ny*wb*.32),
          (tx-nx*wt*.30,ty-ny*wt*.30)],(255,218,142),1.8,.9)
    line([(bx+nx*wb*.34,by+ny*wb*.34),
          (tx+nx*wt*.33,ty+ny*wt*.33)],(92,57,30),1.8,.9)
    for j in range(3):
        off=(j-1)*wb*.13
        line([(bx+nx*off,by+ny*off),
              (bx+dx*.46+nx*off*.7,by+dy*.46+ny*off*.7),
              (tx+nx*off*.4,ty+ny*off*.4)],
             (115,77,37),.8,.38)
    for f in [.025,.042]:
        x,y=bx+dx*f,by+dy*f
        line([(x-nx*wb*.46,y-ny*wb*.46),(x+nx*wb*.46,y+ny*wb*.46)],
             (84,59,34),1.8,.75)

chopstick((744,553),(918,145),11,4.2)
chopstick((777,560),(971,177),11,4.2)

# Rice fingers wrap over the sticks; seaweed marks the flexing joints.
rice([(777,421),(790,406),(804,407),(820,420),(816,433),
      (803,435),(791,423),(784,435)],80,.98)
nori([(802,409),(810,414),(815,423),(810,431),(803,426)],
     (30,43,29),25)
rice([(815,425),(827,418),(842,423),(853,436),(848,449),
      (836,452),(829,440),(819,440)],90,.91)
nori([(834,422),(841,425),(849,435),(843,441),(836,433)],
     (28,42,29),30)
rice([(810,448),(822,439),(835,448),(839,462),(829,474),
      (814,470),(804,459)],72,.90)
nori([(825,446),(834,450),(837,460),(830,464),(825,455)],
     (25,39,28),25)
rice([(773,434),(784,429),(796,439),(808,443),(809,456),
      (798,464),(784,453),(774,450)],85,1.0)
line([(776,435),(786,435),(799,447)],(255,239,192),2.8,.9)

# Small foreground people and lanterns reinforce the extraordinary scale.
def person(x,y,h,coat):
    canvas.ellipse(x,y-h*.83,h*.095,h*.105,(22,32,30))
    poly([(x-h*.12,y-h*.70),(x+h*.10,y-h*.69),
          (x+h*.18,y-h*.26),(x-h*.16,y-h*.26)],coat)
    line([(x-h*.07,y-h*.3),(x-h*.10,y)],(17,28,28),max(2,h*.07))
    line([(x+h*.07,y-h*.3),(x+h*.12,y)],(17,28,28),max(2,h*.07))
    line([(x-h*.1,y-h*.63),(x-h*.26,y-h*.4)],coat,max(2,h*.07))
    line([(x+h*.10,y-h*.64),(x+h*.23,y-h*.47)],coat,max(2,h*.07))
    line([(x-h*.08,y-h*.67),(x-h*.14,y-h*.35)],(158,126,76),1.3,.65)
    line([(x-h*.28,y+2),(x+h*.40,y+2)],(14,27,27),3,.75)

person(179,948,36,(46,59,53))
person(213,944,29,(91,70,44))
person(842,948,32,(43,55,51))
person(872,951,26,(106,74,42))
# One upturned arm, tiny compared with the robot.
line([(846,928),(855,916),(859,913)],(43,55,51),2.5)
for x,y in [(102,868),(198,878),(832,870),(970,862)]:
    line([(x,y-14),(x,y-4)],(26,36,30),1.5)
    canvas.ellipse(x,y,4.6,7,(165,81,34))
    canvas.ellipse(x-1,y-1,2.6,5,(242,168,71))
    line([(x-3,y-6),(x+3,y-6)],(54,49,31),1.6)
    line([(x-3,y+6),(x+3,y+6)],(54,49,31),1.6)

# Flecks of paint, dust, and steam at the feet; sparse broken edge lights.
for i in range(170):
    x=random.uniform(260,758)
    y=random.uniform(920,991)
    if random.random()<.7:
        c=random.choice([(139,131,89),(92,103,82),(177,149,96),(53,71,63)])
        line([(x,y),(x+random.uniform(2,10),y-random.uniform(0,2))],
             c,random.uniform(.8,2.6),random.uniform(.16,.5))
for i in range(110):
    x=random.uniform(90,955)
    y=random.uniform(120,853)
    if (x<255 or x>860) and random.random()<.7:
        line([(x,y),(x+random.uniform(1,3),y-2)],
             (196,165,99),random.uniform(.7,1.7),random.uniform(.12,.4))

# Deliberate impasto accents on the illuminated silhouette.
for pts,c,w in [
    ([(282,327),(301,311),(323,307)],(243,222,167),2.6),
    ([(256,558),(266,580)],(255,194,133),2.2),
    ([(375,805),(368,830)],(255,190,129),2.5),
    ([(316,933),(347,935)],(255,239,193),2.4),
    ([(578,939),(609,942)],(222,214,165),2.1),
    ([(403,210),(400,220)],(255,239,187),2.7),
    ([(448,118),(468,119)],(255,223,176),2.6)
]:
    line(pts,c,w,.85)
