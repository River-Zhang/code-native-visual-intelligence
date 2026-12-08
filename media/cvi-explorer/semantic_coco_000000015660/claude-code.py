# Semantic segmentation: windsurfer scene
# Classes present: person (1), surfboard (1), kite (4). Everything else background.

def seg(points, cls):
    canvas.polygon(points, PALETTE[cls])

def bar(pts, cls, w):
    canvas.stroke(pts, PALETTE[cls], width=w)

# ---- surfboard (white/blue board in the shallows) ----
board = [
    (150, 261), (168, 253), (190, 247), (214, 241), (238, 236), (254, 234),
    (264, 236), (258, 243), (238, 250), (212, 257), (184, 264), (162, 269),
    (152, 267),
]
seg(board, "surfboard")

# ---- person (windsurfer in black wetsuit with red stripe) ----
person = [
    (149.5, 148.5), (158.5, 147.5), (163.5, 151.5), (166.0, 157.0),
    (164.0, 164.0), (167.0, 170.0), (168.0, 180.0), (166.5, 192.0),
    (165.0, 204.0), (163.0, 216.0), (156.0, 220.0), (148.0, 217.0),
    (144.0, 210.0), (140.0, 201.0), (133.0, 197.0), (126.0, 200.0),
    (119.5, 203.5), (113.0, 202.0), (114.5, 196.0), (120.0, 191.0),
    (127.0, 186.0), (133.0, 180.0), (137.0, 173.0), (140.5, 167.0),
    (145.0, 162.0), (146.0, 155.0),
]
seg(person, "person")

# ---- kites ----
# yellow/black kite upper left
bar([(78, 53), (73, 47), (71.5, 40), (74, 34), (79, 30), (85, 28.5),
     (90, 31), (93, 35)], "kite", 4.5)
# small orange kite near top centre
bar([(186.5, 40.5), (183.5, 45.5), (183.5, 51.0), (187.5, 56.0)], "kite", 3.2)
# pale blue arc kite top right
bar([(370, 38), (368, 32), (372.5, 26.5), (379, 24.5), (385, 24.5),
     (390.5, 27.5)], "kite", 3.0)
# tiny distant kite at right
bar([(484.5, 89), (482.5, 93.5), (484, 98.5)], "kite", 2.4)
