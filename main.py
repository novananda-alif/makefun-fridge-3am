import os, struct, zlib, math
W = H = 800
px = bytearray(W * H * 3)

def C(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def put(x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def rect(x, y, w, h, col):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            put(xx, yy, col)

def ellipse(cx, cy, rx, ry, col):
    for yy in range(int(cy - ry), int(cy + ry + 1)):
        for xx in range(int(cx - rx), int(cx + rx + 1)):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                put(xx, yy, col)

def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)

def line(x1, y1, x2, y2, col, t=6):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(n + 1):
        x = x1 + (x2 - x1) * i / n
        y = y1 + (y2 - y1) * i / n
        circle(x, y, t / 2, col)

def tri(x1, y1, x2, y2, x3, y3, col):
    minx, maxx = int(min(x1, x2, x3)), int(max(x1, x2, x3))
    miny, maxy = int(min(y1, y2, y3)), int(max(y1, y2, y3))
    d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    if d == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y2 - y3) * (xx - x3) + (x3 - x2) * (yy - y3)) / d
            b = ((y3 - y1) * (xx - x3) + (x1 - x3) * (yy - y3)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                put(xx, yy, col)

def outline_rect(x, y, w, h, col, t=5):
    rect(x, y, w, t, col); rect(x, y + h - t, w, t, col)
    rect(x, y, t, h, col); rect(x + w - t, y, t, h, col)

def save(path):
    raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)

# --- scene: fridge interior at night ---
# dark room / fridge cavity, cold glow from top
rect(0, 0, W, H, C('#0b1e2e'))
rect(45, 35, 710, 730, C('#cfeef2'))
rect(65, 55, 670, 690, C('#173f55'))
# glow cone from fridge light
tri(400, 70, 110, 745, 690, 745, C('#245a73'))
circle(400, 78, 34, C('#fff3a6')); circle(400, 78, 20, C('#fffbd1'))
# shelves
for y in (250, 555):
    rect(80, y, 640, 16, C('#9fd8e2'))
    rect(80, y + 16, 640, 6, C('#5b93a8'))
rect(80, 730, 640, 15, C('#9fd8e2'))

# clock showing 3:00 (no words needed)
circle(140, 140, 52, C('#ffffff')); circle(140, 140, 52, C('#ffffff'))
for a in range(0, 360, 30):
    x = 140 + 42 * math.sin(math.radians(a)); y = 140 - 42 * math.cos(math.radians(a))
    circle(x, y, 4, C('#173f55'))
line(140, 140, 140, 105, C('#173f55'), 8)   # minute hand up
line(140, 140, 172, 140, C('#e63946'), 10)  # hour hand at 3
circle(140, 140, 7, C('#173f55'))

# sleepy jars on top shelf
for (x, col, lid) in [(250, '#ffb703', '#e63946'), (350, '#90e0a0', '#2a9d8f'), (560, '#ff8fab', '#7b2cbf')]:
    rect(x, 165, 72, 85, C(col)); rect(x - 4, 148, 80, 20, C(lid))
    line(x + 18, 205, x + 32, 205, C('#173f55'), 5)
    line(x + 42, 205, x + 56, 205, C('#173f55'), 5)  # closed eyes
# a carrot sneaking on top shelf
tri(660, 250, 690, 165, 720, 250, C('#fb8500'))
line(690, 168, 672, 128, C('#2a9d8f'), 9); line(690, 168, 692, 122, C('#2a9d8f'), 9)
line(690, 168, 712, 132, C('#2a9d8f'), 9)
circle(682, 212, 6, C('#173f55')); circle(702, 212, 6, C('#173f55'))

# --- leftovers queue (left, caught in the act) ---
def leftover(x, y, w, h, body, lid, look=8):
    rect(x, y, w, h, C(body)); rect(x - 6, y - 18, w + 12, 22, C(lid))
    # wide guilty eyes looking toward the cake
    for ex in (x + w * 0.35, x + w * 0.68):
        circle(ex, y + h * 0.42, 13, C('#ffffff'))
        circle(ex + look, y + h * 0.42, 6, C('#111111'))
    ellipse(x + w / 2, y + h * 0.72, 12, 8, C('#173f55'))  # oops mouth
    line(x + 8, y + h, x - 8, y + h + 26, C('#173f55'), 8)   # little legs
    line(x + w - 8, y + h, x + w + 14, y + h + 26, C('#173f55'), 8)

leftover(105, 420, 105, 105, '#ffd166', '#e63946')
leftover(125, 310, 88, 82, '#a7e8bd', '#2a9d8f')

# --- milk carton bouncer (centre) ---
# flashlight beam onto the leftovers first, so it sits behind him
tri(318, 445, 205, 385, 205, 505, C('#ffe66d'))
tri(318, 445, 228, 405, 228, 485, C('#fff3a6'))
# carton body + folded top
rect(335, 330, 130, 200, C('#ffffff'))
tri(335, 330, 400, 262, 465, 330, C('#eaf6fb'))
rect(382, 248, 36, 28, C('#2196c9'))  # cap
rect(335, 470, 130, 60, C('#2196c9'))  # blue band / uniform
circle(400, 500, 17, C('#ffd166'))    # badge
# sunglasses
rect(348, 360, 104, 34, C('#111111'))
rect(390, 368, 20, 8, C('#111111'))
rect(358, 366, 26, 9, C('#5a6b7a')); rect(412, 366, 26, 9, C('#5a6b7a'))
line(378, 435, 422, 435, C('#173f55'), 8)  # flat serious mouth
# stop arm toward leftovers + flashlight
line(340, 455, 292, 470, C('#ffffff'), 22)
circle(282, 472, 20, C('#ffffff'))
for fx in (262, 278, 294):
    line(fx, 458, fx - 4, 428, C('#ffffff'), 11)
rect(300, 428, 34, 30, C('#333333')); rect(292, 424, 14, 38, C('#ffd166'))
# other arm crossed / on hip, legs
line(460, 450, 505, 500, C('#ffffff'), 22); circle(508, 503, 16, C('#ffffff'))
line(365, 530, 355, 552, C('#173f55'), 12); line(435, 530, 448, 552, C('#173f55'), 12)
ellipse(348, 556, 24, 9, C('#111111')); ellipse(456, 556, 24, 9, C('#111111'))

# --- VIP cake behind a velvet rope (right) ---
tri(620, 270, 520, 555, 725, 555, C('#3d7ea6'))  # spotlight
# cake stand + cake
rect(612, 505, 16, 42, C('#c0c8ce')); ellipse(620, 550, 62, 12, C('#c0c8ce'))
ellipse(620, 505, 88, 16, C('#e8eef2'))
rect(545, 425, 150, 72, C('#ff8fab'))
ellipse(620, 425, 75, 20, C('#fff0f3'))
for cx in (565, 600, 638, 675):
    circle(cx, 418, 13, C('#e63946')); circle(cx - 4, 413, 4, C('#ffb3c1'))
rect(545, 458, 150, 14, C('#fff0f3'))
# smug cake eyes
circle(595, 445, 6, C('#173f55')); circle(645, 445, 6, C('#173f55'))
line(605, 462, 638, 456, C('#173f55'), 6)
# velvet rope posts + sagging rope
for rx in (520, 720):
    rect(rx - 5, 470, 10, 82, C('#ffd166')); circle(rx, 464, 13, C('#ffd166'))
    ellipse(rx, 554, 24, 8, C('#ffd166'))
for i in range(41):
    t = i / 40
    x = 520 + 200 * t
    y = 478 + 42 * math.sin(math.pi * t)
    circle(x, y, 9, C('#c1121f'))

# --- bottom shelf: vegetables having a tiny party ---
for (x, col) in [(150, '#2a9d8f'), (240, '#fb8500'), (620, '#90e0a0')]:
    ellipse(x, 665, 42, 52, C(col))
    circle(x - 14, 652, 6, C('#173f55')); circle(x + 14, 652, 6, C('#173f55'))
    line(x - 14, 678, x + 14, 678, C('#173f55'), 6)
    line(x - 40, 660, x - 68, 622, C(col), 13)  # arms up
    line(x + 40, 660, x + 68, 622, C(col), 13)
# cheese wedge DJ in the middle bottom
tri(345, 715, 455, 715, 455, 625, C('#ffd60a'))
for (hx, hy, hr) in [(420, 685, 13), (382, 700, 9), (438, 648, 8)]:
    circle(hx, hy, hr, C('#e0a800'))
circle(448, 662, 16, C('#111111'))  # one DJ headphone cup on the cheese
# confetti dots
for (x, y, col) in [(120, 610, '#ff8fab'), (300, 600, '#ffd166'), (520, 610, '#90e0a0'),
                    (700, 600, '#ffd166'), (410, 585, '#ff8fab'), (200, 585, '#7bdff2')]:
    circle(x, y, 7, C(col))

if __name__ == '__main__':
    out = os.environ.get('OUTPUT_DIR', '/output')
    save(os.path.join(out, 'entry.png'))
    print('wrote', os.path.join(out, 'entry.png'))
