import os, struct, zlib, math, random

W = H = 1024
buf = bytearray(W * H * 4)

def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 4
        # pad 3-tuple to 4-tuple with alpha 255
        if len(c) == 3:
            c = (c[0], c[1], c[2], 255)
        if a == 255:
            buf[i:i+4] = c
        else:
            ia = 255 - a
            buf[i] = (buf[i] * ia + c[0] * a) // 255
            buf[i+1] = (buf[i+1] * ia + c[1] * a) // 255
            buf[i+2] = (buf[i+2] * ia + c[2] * a) // 255
            buf[i+3] = 255

def rect(x, y, w, h, c, a=255):
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            px(xx, yy, c, a)

def circ(x, y, r, c, a=255):
    r2 = r * r
    for yy in range(y-r, y+r+1):
        dy = yy - y
        dx = int(math.sqrt(max(0, r2 - dy*dy)))
        for xx in range(x-dx, x+dx+1):
            px(xx, yy, c, a)

def ellipse(x, y, rx, ry, c, a=255):
    for yy in range(y-ry, y+ry+1):
        dy = yy - y
        dx = int(rx * math.sqrt(max(0, 1 - dy*dy/(ry*ry))))
        for xx in range(x-dx, x+dx+1):
            px(xx, yy, c, a)

def line(x1, y1, x2, y2, c, t=1, a=255):
    dx = abs(x2-x1); dy = abs(y2-y1)
    sx = 1 if x1<x2 else -1; sy = 1 if y1<y2 else -1
    err = dx - dy
    while True:
        for tx in range(t):
            for ty in range(t):
                px(x1+tx, y1+ty, c, a)
        if x1==x2 and y1==y2: break
        e2 = 2*err
        if e2 > -dy: err -= dy; x1 += sx
        if e2 < dx: err += dx; y1 += sy

def poly(pts, c, a=255):
    if len(pts) < 3: return
    miny = min(p[1] for p in pts); maxy = max(p[1] for p in pts)
    for yy in range(miny, maxy+1):
        xs = []
        for i in range(len(pts)):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
            if (y1<=yy<y2) or (y2<=yy<y1):
                xs.append(x1 + (yy-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs), 2):
            if i+1 < len(xs):
                for xx in range(int(xs[i]), int(xs[i+1])+1):
                    px(xx, yy, c, a)

def rrect(x, y, w, h, r, c, a=255):
    rect(x+r, y, w-2*r, h, c, a)
    rect(x, y+r, r, h-2*r, c, a)
    rect(x+w-r, y+r, r, h-2*r, c, a)
    circ(x+r, y+r, r, c, a)
    circ(x+w-r-1, y+r, r, c, a)
    circ(x+r, y+h-r-1, r, c, a)
    circ(x+w-r-1, y+h-r-1, r, c, a)

def png_write(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y*W*4:(y+1)*W*4])
    comp = zlib.compress(raw, 9)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0))
    out += chunk(b'IDAT', comp)
    out += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(out)

FONT = {
    'C':[0b01110,0b10001,0b10000,0b10000,0b10000,0b10001,0b01110],
    'L':[0b10000,0b10000,0b10000,0b10000,0b10000,0b10000,0b11111],
    'O':[0b01110,0b10001,0b10001,0b10001,0b10001,0b10001,0b01110],
    'S':[0b01111,0b10000,0b10000,0b01110,0b00001,0b00001,0b11110],
    'E':[0b11111,0b10000,0b10000,0b11110,0b10000,0b10000,0b11111],
    'D':[0b11110,0b10001,0b10001,0b10001,0b10001,0b10001,0b11110],
}

def text(x, y, s, sc=1, c=(255,255,255), a=255):
    for ch in s:
        if ch not in FONT: continue
        g = FONT[ch]
        for ry, row in enumerate(g):
            for rx in range(5):
                if row & (16>>rx):
                    rect(x+rx*sc, y+ry*sc, sc, sc, c, a)
        x += 6*sc

def draw():
    # background amber wall
    rect(0, 0, W, H, (180,140,90))
    # floor boards
    for i in range(12):
        yy = H - 120 + i*10
        rect(0, yy, W, 8, (100,70,40))
        rect(0, yy+8, W, 2, (80,55,35))
    # left arched window
    wx, wy = 80, 100
    rect(wx, wy, 180, 220, (20,20,50))
    rect(wx, wy, 180, 160, (10,10,30))
    for yy in range(wy, wy+160):
        dx = int(90*math.sqrt(max(0,1-(yy-wy-80)**2/6400)))
        px(wx+90-dx, yy, (255,255,255,20))
        px(wx+90+dx, yy, (255,255,255,20))
    ellipse(wx+90, wy+80, 90, 80, (5,5,20))
    # snow on sill
    rect(wx, wy+160, 180, 15, (255,255,255,200))
    # moon
    circ(wx+90, wy+40, 30, (255,255,200,200))
    circ(wx+90, wy+40, 25, (10,10,30))
    # half curtain
    for yy in range(wy+160, wy+220):
        px(wx, yy, (180,30,30,200))
        px(wx+179, yy, (180,30,30,200))
    # string lights across top
    for i in range(20):
        xx = 50 + i*48
        circ(xx, 40, 8, (255,255,180,230))
        circ(xx, 40, 5, (255,255,100,255))
        line(xx, 48, xx+24, 48, (60,40,20), 2)
    # wreath
    for a in range(0,360,15):
        r=math.radians(a)
        circ(880+int(50*math.cos(r)), 120+int(40*math.sin(r)), 12, (30,90,30,180))
    circ(880, 120, 35, (30,90,30,150))
    circ(880, 120, 25, (180,140,90))
    # wall clock at 2
    circ(200, 120, 40, (255,255,255))
    circ(200, 120, 35, (20,20,20))
    line(200,120, 200+int(25*math.sin(math.radians(60))), 120-int(25*math.cos(math.radians(60))), (255,255,255), 2)
    line(200,120, 200+int(30*math.sin(math.radians(0))), 120-int(30*math.cos(math.radians(0))), (255,255,255), 3)


def draw():
    # background amber wall
    rect(0, 0, W, H, (180,140,90))
    # floor boards
    for i in range(12):
        yy = H - 120 + i*10
        rect(0, yy, W, 8, (100,70,40))
        rect(0, yy+8, W, 2, (80,55,35))
    # left arched window
    wx, wy = 80, 100
    rect(wx, wy, 180, 220, (20,20,50))
    rect(wx, wy, 180, 160, (10,10,30))
    for yy in range(wy, wy+160):
        dx = int(90*math.sqrt(max(0,1-(yy-wy-80)**2/6400)))
        px(wx+90-dx, yy, (255,255,255,20))
        px(wx+90+dx, yy, (255,255,255,20))
    ellipse(wx+90, wy+80, 90, 80, (5,5,20))
    # snow on sill
    rect(wx, wy+160, 180, 15, (255,255,255,200))
    # moon
    circ(wx+90, wy+40, 30, (255,255,200,200))
    circ(wx+90, wy+40, 25, (10,10,30))
    # half curtain
    for yy in range(wy+160, wy+220):
        px(wx, yy, (180,30,30,200))
        px(wx+179, yy, (180,30,30,200))
    # string lights across top
    for i in range(20):
        xx = 50 + i*48
        circ(xx, 40, 8, (255,255,180,230))
        circ(xx, 40, 5, (255,255,100,255))
        # twinkle highlight
        circ(xx-2, 37, 2, (255,255,255,200))
        line(xx, 48, xx+24, 48, (60,40,20), 2)
    # wreath
    for a in range(0,360,15):
        r=math.radians(a)
        circ(880+int(50*math.cos(r)), 120+int(40*math.sin(r)), 12, (30,90,30,180))
    circ(880, 120, 35, (30,90,30,150))
    circ(880, 120, 25, (180,140,90))
    # wall clock at 2
    circ(200, 120, 40, (255,255,255))
    circ(200, 120, 35, (20,20,20))
    line(200,120, 200+int(25*math.sin(math.radians(60))), 120-int(25*math.cos(math.radians(60))), (255,255,255), 2)
    line(200,120, 200+int(30*math.sin(math.radians(0))), 120-int(30*math.cos(math.radians(0))), (255,255,255), 3)
    # window star twinkles
    random.seed(456)
    for _ in range(15):
        sx = wx + random.randint(10, 160)
        sy = wy + random.randint(10, 150)
        ss = random.randint(1, 2)
        sa = random.randint(150, 255)
        circ(sx, sy, ss, (255,255,200,sa))
    # right brick oven
    ox, oy = 700, 500
    rect(ox, oy, 280, 300, (140,60,40))
    for by in range(oy, oy+300, 30):
        for bx in range(ox, ox+280, 60):
            rect(bx+(by//30%2)*30, by, 58, 28, (120,50,35))
    # oven mouth glow
    ellipse(ox+140, oy+80, 80, 40, (255,120,30,200))
    ellipse(ox+140, oy+80, 70, 35, (255,60,10,220))
    # flames
    for f in range(12):
        fx = ox+140 + random.randint(-50,50)
        fy = oy+80 + random.randint(-30,30)
        fs = random.randint(5,15)
        circ(fx, fy, fs, (255,200,50,200))
        circ(fx, fy, fs//2, (255,255,150,230))
    # croissant tray
    rect(ox+40, oy+150, 200, 80, (200,160,100))
    for cx in range(ox+50, ox+220, 45):
        poly([(cx,oy+200),(cx+15,oy+160),(cx+30,oy+200),(cx+20,oy+180),(cx+10,oy+180)], (220,180,120))
    # stockings
    for sx in [ox+20, ox+230]:
        poly([(sx,oy+250),(sx+30,oy+250),(sx+25,oy+300),(sx+5,oy+300)], (200,30,30))
        rect(sx, oy+245, 30, 10, (255,255,255))
    # wooden counter center-bottom
    cx, cy = 150, 750
    rect(cx, cy, 720, 180, (120,80,50))
    rect(cx, cy, 720, 10, (100,65,40))
    # flour dust
    random.seed(42)
    for _ in range(350):
        px(cx+random.randint(0,720), cy+random.randint(0,80), (255,255,255, random.randint(60, 180)))
    # paw prints
    for px0 in [cx+100, cx+250, cx+400, cx+550]:
        circ(px0, cy+50, 12, (80,50,30))
        for t in range(4):
            circ(px0+15+t*8, cy+45, 6, (80,50,30))
    # gingerbread plate
    rect(cx+120, cy+20, 100, 80, (255,240,220))
    poly([(cx+170,cy+30),(cx+190,cy+60),(cx+200,cy+30),(cx+185,cy+45),(cx+175,cy+45)], (120,70,30))
    # candy jar
    rrect(cx+500, cy+10, 80, 120, 10, (200,200,200,200))
    rect(cx+505, cy+15, 70, 100, (255,100,100,150))
    rect(cx+505, cy+15, 70, 50, (100,200,100,150))
    rect(cx+505, cy+65, 70, 50, (100,100,255,150))
    # cocoa mug
    rrect(cx+620, cy+20, 60, 80, 8, (80,50,30))
    rect(cx+625, cy+25, 50, 70, (40,25,15))
    rect(cx+675, cy+40, 10, 40, (80,50,30))
    rect(cx+625, cy+25, 50, 8, (255,255,255,100))
    # garland front
    for gx in range(cx+20, cx+700, 40):
        circ(gx, cy+5, 10, (30,100,30))
        circ(gx+5, cy+5, 3, (255,50,50))
        circ(gx+15, cy+5, 3, (50,50,255))
        circ(gx+25, cy+5, 3, (255,200,50))
    # big tilted CLOSED sign top right
    sign_x, sign_y = 650, 80
    poly([(sign_x,sign_y),(sign_x+280,sign_y-20),(sign_x+280,sign_y+60),(sign_x,sign_y+80)], (200,30,30))
    text(sign_x+20, sign_y+15, "CLOSED", 3, (255,255,255))
    # strings
    line(sign_x, sign_y, sign_x-30, sign_y-50, (100,70,40), 3)
    line(sign_x+280, sign_y-20, sign_x+310, sign_y-70, (100,70,40), 3)
    # falling snow sparkles
    random.seed(123)
    for _ in range(120):
        sx = random.randint(0, W)
        sy = random.randint(0, H//2)
        ss = random.randint(1, 3)
        sa = random.randint(100, 255)
        circ(sx, sy, ss, (255,255,255,sa))
    # enhanced oven glow rays
    for r in range(5):
        angle = math.radians(-90 + r * 30)
        l = 60 + r * 10
        line(ox+140, oy+80,
             ox+140 + int(l * math.cos(angle)),
             oy+80 + int(l * math.sin(angle)),
             (255, 100, 20, 80 - r * 12), 2)
    # tiny ember sparkles near oven
    random.seed(999)
    for _ in range(30):
        ex = ox + 140 + random.randint(-70, 70)
        ey = oy + 80 + random.randint(-50, 50)
        circ(ex, ey, 1, (255, 200, 80, random.randint(120, 255)))
    # draw the hero cat
    draw_cat()

def draw_cat():
    # ===== TAIL =====
    # Thick orange striped curve from (600,700) curling to (700,560)
    # Multiple segments with darker orange stripes
    tail_segments = [
        (600, 700, 25),
        (615, 685, 24),
        (630, 670, 23),
        (645, 655, 22),
        (660, 640, 21),
        (675, 620, 20),
        (688, 595, 19),
        (700, 560, 18),
    ]
    for i, (tx, ty, tr) in enumerate(tail_segments):
        circ(tx, ty, tr, (220, 140, 40))  # base orange
        if i % 2 == 0:
            circ(tx, ty, tr - 4, (180, 100, 20))  # darker stripe
    # Connect segments with lines for smooth curve
    for i in range(len(tail_segments) - 1):
        x1, y1, r1 = tail_segments[i]
        x2, y2, r2 = tail_segments[i + 1]
        line(x1, y1, x2, y2, (220, 140, 40), max(r1, r2) // 2)
        if i % 2 == 0:
            line(x1, y1, x2, y2, (180, 100, 20), max(r1, r2) // 3)

    # ===== BODY =====
    # Big orange ellipse center (470,640) rx=150 ry=170
    ellipse(470, 640, 150, 170, (220, 140, 40))
    # Belly cream ellipse (470,680) rx=95 ry=120
    ellipse(470, 680, 95, 120, (255, 245, 220))
    
    # ===== RED APRON =====
    # Poly/rect over belly from y=560 to 780 width 190
    apron_color = (180, 30, 30)
    # Main apron body
    poly([
        (375, 560), (565, 560),
        (565, 780), (375, 780)
    ], apron_color)
    # White pocket rect
    rect(425, 620, 90, 70, (255, 255, 255))
    rect(430, 625, 80, 60, (240, 240, 240))
    # Apron straps lines to neck
    line(400, 560, 400, 480, apron_color, 4)
    line(540, 560, 540, 480, apron_color, 4)
    # Strap connectors at neck
    line(400, 480, 540, 480, apron_color, 3)

    # ===== ARMS =====
    # Left arm: thick orange line from (350,600) to (300,720) with paw circ at end
    line(350, 600, 300, 720, (220, 140, 40), 20)
    circ(300, 720, 28, (220, 140, 40))  # paw
    # Rolling pin: horizontal tan rect x=210..390 y=730..758 with handles
    rect(210, 730, 180, 28, (200, 160, 100))  # pin body
    circ(205, 744, 16, (160, 120, 80))  # left handle
    circ(395, 744, 16, (160, 120, 80))  # right handle
    # Pale dough ellipse under it on counter
    ellipse(300, 770, 80, 15, (255, 245, 220, 180))
    
    # Right arm raised: thick line (590,590) to (680,470)
    line(590, 590, 680, 470, (220, 140, 40), 18)
    # Paw circ r=34 at (690,455) with toe lines
    circ(690, 455, 34, (220, 140, 40))
    # Toe lines
    line(675, 440, 665, 420, (180, 100, 20), 2)
    line(690, 435, 690, 415, (180, 100, 20), 2)
    line(705, 440, 715, 420, (180, 100, 20), 2)

    # ===== HEAD/STARTLED FACE =====
    # Head: orange circ center (470,420) r=135
    circ(470, 420, 135, (220, 140, 40))
    # Ears: two orange triangles poly at top left/right with pink inner triangles
    # Left ear
    poly([(360, 320), (330, 220), (400, 280)], (220, 140, 40))
    poly([(355, 315), (335, 240), (385, 270)], (255, 180, 180))
    # Right ear
    poly([(580, 320), (610, 220), (540, 280)], (220, 140, 40))
    poly([(585, 315), (605, 240), (555, 270)], (255, 180, 180))
    # Forehead stripes: 3 short dark lines
    line(430, 330, 410, 310, (180, 100, 20), 3)
    line(470, 325, 470, 300, (180, 100, 20), 3)
    line(510, 330, 530, 310, (180, 100, 20), 3)
    # Cheek stripes
    line(370, 400, 350, 390, (180, 100, 20), 2)
    line(365, 420, 345, 415, (180, 100, 20), 2)
    line(570, 400, 590, 390, (180, 100, 20), 2)
    line(575, 420, 595, 415, (180, 100, 20), 2)
    
    # Face startled at viewer
    # Two big white eye ellipses at (420,415) and (520,415) rx=30 ry=38
    ellipse(420, 415, 30, 38, (255, 255, 255))
    ellipse(520, 415, 30, 38, (255, 255, 255))
    # Green iris circ r=17
    circ(420, 415, 17, (50, 180, 80))
    circ(520, 415, 17, (50, 180, 80))
    # Black pupil r=8
    circ(420, 415, 8, (0, 0, 0))
    circ(520, 415, 8, (0, 0, 0))
    # White highlight dot
    circ(415, 410, 3, (255, 255, 255))
    circ(515, 410, 3, (255, 255, 255))
    # Raised brow lines above eyes angled
    line(395, 385, 440, 375, (180, 100, 20), 3)
    line(500, 375, 545, 385, (180, 100, 20), 3)
    # Pink nose small triangle at (470,465)
    poly([(470, 465), (462, 480), (478, 480)], (255, 150, 150))
    # Open mouth dark ellipse (470,500) rx=16 ry=20 with pink tongue
    ellipse(470, 500, 16, 20, (40, 20, 10))
    ellipse(470, 505, 10, 12, (255, 130, 130))
    # Whiskers: 3 white/dark lines each cheek
    # Left whiskers
    line(350, 450, 310, 440, (255, 255, 255), 2)
    line(350, 465, 310, 470, (255, 255, 255), 2)
    line(350, 480, 310, 500, (255, 255, 255), 2)
    line(345, 450, 305, 435, (100, 60, 30), 1)
    line(345, 465, 305, 475, (100, 60, 30), 1)
    line(345, 480, 305, 495, (100, 60, 30), 1)
    # Right whiskers
    line(590, 450, 630, 440, (255, 255, 255), 2)
    line(590, 465, 630, 470, (255, 255, 255), 2)
    line(590, 480, 630, 500, (255, 255, 255), 2)
    line(595, 450, 635, 435, (100, 60, 30), 1)
    line(595, 465, 635, 475, (100, 60, 30), 1)
    line(595, 480, 635, 495, (100, 60, 30), 1)
    # Flour smudge: white translucent circ on left cheek
    circ(380, 440, 18, (255, 255, 255, 180))
    
    # ===== CHEF HAT TILTED =====
    # White ellipse band over top of head rotated effect via offset ellipses
    # Band rect/ellipse center (455,300) rx=110 ry=34
    ellipse(455, 300, 110, 34, (255, 255, 255))
    ellipse(455, 300, 100, 28, (240, 240, 240))
    # Three big white circ puffs
    circ(380, 265, 55, (255, 255, 255))
    circ(460, 240, 68, (255, 255, 255))
    circ(540, 268, 55, (255, 255, 255))
    # Light grey shading arcs (using smaller circles for shading effect)
    circ(390, 255, 25, (220, 220, 220))
    circ(470, 230, 30, (220, 220, 220))
    circ(550, 258, 25, (220, 220, 220))
    
    # ===== FEET/PAWS AT BOTTOM =====
    # Feet/paws at bottom if visible
    ellipse(400, 790, 40, 20, (220, 140, 40))
    ellipse(540, 790, 40, 20, (220, 140, 40))
    # Paw toes
    for tx in [385, 400, 415]:
        circ(tx, 785, 8, (180, 100, 20))
    for tx in [525, 540, 555]:
        circ(tx, 785, 8, (180, 100, 20))
    # Flour paw prints near counter
    for px0 in [370, 420, 520, 570]:
        circ(px0, 760, 10, (255, 255, 255, 150))
        for t in range(3):
            circ(px0+12+t*7, 755, 5, (255, 255, 255, 120))
    # Extra flour dust on cat's back and apron
    random.seed(777)
    for _ in range(40):
        fx = random.randint(350, 590)
        fy = random.randint(500, 750)
        px(fx, fy, (255, 255, 255, random.randint(80, 180)))
    # Flour on rolling pin
    for _ in range(15):
        fx = random.randint(215, 385)
        fy = random.randint(732, 755)
        px(fx, fy, (255, 255, 255, random.randint(100, 200)))

def main():
    draw()
    out = os.environ.get('OUTPUT', '/output/entry.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    png_write(out)
    print(f'wrote {out}')

# NEXT
if __name__ == '__main__':
    main()