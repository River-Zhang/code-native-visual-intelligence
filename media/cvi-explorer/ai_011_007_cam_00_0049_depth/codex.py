def col(value):
    return depth_color(max(0.0, min(1.0, value)))

clip_number = 0
def plane(points, constant, dx=0.0, dy=0.0):
    global clip_number
    if dx == 0 and dy == 0:
        canvas.polygon(points, col(constant))
        return
    clip_number += 1
    name = 'plane' + str(clip_number)
    canvas.clip(name, points)
    if abs(dy) >= abs(dx):
        ratio = dx / dy
        lower = int(min(0, ratio * W)) - 3
        upper = int(max(H, H + ratio * W)) + 4
        for intercept in range(lower, upper):
            value = constant + dy * intercept
            canvas.stroke([(0, intercept), (W, intercept - ratio * W)], col(value), 1.5, clip=name)
    else:
        ratio = dy / dx
        lower = int(min(0, ratio * H)) - 3
        upper = int(max(W, W + ratio * H)) + 4
        for intercept in range(lower, upper):
            value = constant + dx * intercept
            canvas.stroke([(intercept, 0), (intercept - ratio * H, H)], col(value), 1.5, clip=name)

def line(points, depth, width):
    canvas.stroke(points, col(depth), width)

# The side wall, the back wall, and the floor are the main room planes.
plane([(0,0),(512,0),(512,384),(0,384)], .427, -.00062, .00002)
plane([(238,0),(512,0),(512,152),(278,183)], .278, -.000025, .00006)
plane([(0,280),(279,180),(512,150),(512,384),(0,384)], -.3016, .000338, .0026)

# Recessed shelves and objects on the side wall.
plane([(110,0),(145,0),(174,137),(139,143)], .410, -.00062, .00002)
plane([(113,2),(139,3),(145,30),(120,27)], .398, -.00062, .00002)
plane([(119,34),(146,38),(153,66),(126,63)], .398, -.00062, .00002)
plane([(126,70),(154,74),(161,103),(132,100)], .398, -.00062, .00002)
plane([(133,108),(161,110),(168,135),(140,137)], .398, -.00062, .00002)
plane([(116,28),(146,31),(148,37),(118,34)], .435, -.00062, .00002)
plane([(123,64),(153,67),(155,73),(126,70)], .435, -.00062, .00002)
plane([(130,101),(160,104),(162,110),(133,108)], .435, -.00062, .00002)
for book in range(8):
    x = 122 + book * 3.3
    canvas.polygon([(x,42),(x+2.2,42.5),(x+4,61),(x+1.8,60.5)], col(.338 + .002*(book % 3)))
canvas.ellipse(144, 91, 10, 10, col(.344))
plane([(139,132),(162,128),(162,132),(142,136)], .346)

# A painting lies almost flush with the near wall.
plane([(23,55),(119,65),(135,129),(45,134)], .440, -.00062, .00002)

# Window glass is behind its frame, with the bright outdoors farther away.
plane([(237,0),(464,0),(483,69),(267,128)], .276)
plane([(244,0),(461,0),(477,65),(270,121)], .165, .000015, .00002)
line([(239,-4),(268,125),(480,68),(463,-4)], .282, 5)
for x0, x1, y1 in [(279,304,116),(332,354,103),(387,406,90),(447,463,77)]:
    line([(x0,-5),(x1,y1)], .282, 4)
line([(249,45),(467,-9)], .282, 4)
line([(256,80),(475,26)], .282, 4)
line([(264,115),(480,61)], .282, 4)

# Thin plant stems stand in front of the back wall.
random.seed(8)
for index in range(28):
    rootx = 232 + random.uniform(-4,12)
    topx = 224 + random.uniform(-25,23)
    topy = random.uniform(37,91)
    midx = (rootx + topx) * .5 + random.uniform(-6,6)
    midy = (143 + topy) * .5
    line([(rootx,145),(midx,midy),(topx,topy)], .295 + random.uniform(0,.022), random.choice([.7,1,1.2]))
    if index % 3 == 0:
        line([(midx,midy),(midx+random.uniform(-8,8),midy-23)], .307, .7)

# Sofa feet, just behind the upholstered base.
for points in [[(272,186),(275,186),(280,221),(278,221)],
               [(295,181),(298,181),(302,215),(300,215)],
               [(318,177),(321,177),(325,207),(323,207)],
               [(480,150),(484,150),(489,179),(487,179)]]:
    plane(points, .340)

# Back cushions on the left section, receding toward the room corner.
plane([(90,153),(92,148),(98,144),(109,141),(234,120),(266,119),(273,123),(283,154),(276,182),(105,203)], .408, -.00040, .000015)
plane([(91,151),(95,146),(104,142),(165,132),(177,170),(100,184)], .408, -.00040, .000015)
plane([(165,132),(208,125),(222,166),(177,174)], .408, -.00040, .000015)
plane([(207,126),(245,120),(257,164),(222,170)], .407, -.00040, .000015)

# Right-hand back cushion and the two loose pillows.
plane([(306,112),(311,106),(395,94),(401,95),(407,143),(311,160)], .320, -.00003, .00001)
plane([(217,125),(252,117),(268,111),(274,144),(260,159),(224,162)], .347, -.00008, .00005)
plane([(212,132),(269,120),(279,158),(225,170)], .350, -.00008, .00008)
plane([(262,122),(308,113),(314,152),(271,163)], .341, -.00004, .00006)

# Seat and fascia of the long right section.
plane([(265,156),(469,120),(479,119),(485,122),(487,143),(487,157),(296,192),(277,192)], .401, -.00009, .00001)
plane([(269,156),(470,120),(480,119),(485,123),(486,137),(284,173),(276,175)], .036, .00010, .00175)
plane([(279,174),(486,138),(488,157),(298,191),(279,192)], .373, -.00008, .00001)

# Left seat: its front edge comes diagonally toward the viewer.
plane([(188,182),(254,158),(270,155),(277,157),(280,164),(280,187),(205,223)], .606, -.0010, .00008)
plane([(201,218),(279,184),(279,202),(207,240),(198,236)], .627, -.0010, .00004)
plane([(189,182),(250,161),(271,157),(278,160),(278,176),(205,206)], .563, -.00092, .00012)

# The broad, near arm is a mostly vertical face.
plane([(71,178),(74,175),(177,157),(188,157),(194,161),(207,224),(206,239),(100,251)], .475, -.00030, .000015)
plane([(174,160),(185,158),(193,161),(205,217),(205,225),(195,225)], .457, -.00024, .000015)

# Ottoman, with a top plane and a vertical upholstered face.
plane([(84,254),(87,248),(96,243),(169,231),(187,230),(203,233),(218,240),(225,248),(227,258),(229,276),(228,282),(222,286),(113,316),(105,316),(98,312),(90,302),(85,290),(83,266)], .595, -.00037, .00001)
plane([(84,254),(87,248),(97,243),(169,231),(187,230),(203,233),(218,240),(224,248),(226,258),(110,282),(101,282),(94,278),(86,271),(83,263)], -.035, .00026, .0020)

# Coffee table legs and the front edge are vertical; its top is a plane.
plane([(285,235),(322,232),(316,278),(312,278)], .526, -.00004, .00001)
plane([(495,209),(512,207),(512,244),(508,237)], .510, -.00004, .00001)
plane([(284,233),(512,209),(512,219),(289,245)], .517, .00002, .00001)
plane([(284,235),(325,192),(502,170),(512,179),(512,211)], -.299, .00039, .0030)

# A thin magazine sits on the tabletop, at the same depth as that surface.
plane([(330,206),(351,194),(386,190),(393,190),(378,201),(366,207)], -.288, .00039, .0030)
