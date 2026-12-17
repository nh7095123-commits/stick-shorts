"""Stop Requested, Part 2 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 2, ['ONLY MY CAMERA', 'COULD SEE HER'], 'FOLLOW FOR PART 3', 1630
HOOK_Y = 640
SCENES = [
    [('creeped out', "So a woman who wasn't on my bus"), ('creeped out', 'held up a note:'), ('creeped out', "don't stop at Mill Road.")],
    [('determined', 'I floored it past the shelter.'), ('shocked', 'The man jumped back.'), ('shocked', "He was pulling on a bridge worker's orange vest.")],
    [('nervous', 'On my screen, the woman stood up'), ('nervous', 'and walked toward me.'), ('creeped out', 'My mirror still showed nobody.')],
    [('dramatic whisper', 'She leaned over my shoulder and pointed.'), ('dramatic whisper', 'Straight ahead.')],
    [('scared', 'Then my radio crackled.'), ('scared', '"Bus 40, stop!'), ('scared', 'The Mill Road bridge is out!"')],
    [('creeped out', 'That man had been trying to save me.'), ('dramatic whisper', 'And the woman on my screen was smiling.')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
CAPC = (34, 44, 80)  # driver's cap, navy
CAMCOL = dict(skin=(196, 206, 196), hair='bun', hair_col=(54, 62, 58), shirt=(120, 132, 126), bottom='pants', bottom_col=(70, 80, 76),
              pearls=False, clip=None)
SCR = (34, 52, 48)
MAN = dict(skin=(200, 150, 116), hair='buzz', hair_col=(30, 26, 24), shirt=(34, 34, 40), top='hoodie', pants=(40, 44, 56), mustache=True)
VEST = (255, 128, 20)

def panels(i, t, T):
    return [[(TOP, 'bus_aisle_night', (432, 520)), (BOT, 'bus_cab_night', (540, 1150))],
            [(TOP, 'bus_shelter_night', (540, 820)), (BOT, 'speed', (24, 30, 44), (36, 42, 60))],
            [(TOP, 'bus_aisle_night', (432, 700), (10, 20, 40, 70)), (BOT, 'speed', (20, 30, 30), (30, 44, 44))],
            [(ONE, 'bus_cab_night', (540, 960))],
            [(ONE, 'bus_cab_night', (540, 960), (40, 0, 0, 60))],
            [(TOP, 'bus_shelter_night', (540, 820)), (BOT, 'speed', (20, 30, 30), (30, 44, 44))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][2][0], g[2]['words'][2][0], g[2]['words'][7][0]],
            lambda: [g[0]['words'][5][0], g[1]['t0'], g[2]['words'][4][0]],
            lambda: [g[0]['words'][1][0], g[0]['words'][6][0], g[1]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0'], g[2]['words'][5][0]],
            lambda: [g[0]['t0'], g[1]['words'][7][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'whoosh')], 2: lambda: [(pp[0], 'whoosh')], 4: lambda: [(pp[0], 'beep'), (pp[2], 'beep')]}.get(i, list)()

# ---------- props ----------
def drv_cap(d, p, s=1.0, col=CAPC, badge=(240, 196, 70)):
    """A bus driver's peaked cap on a girl()/guy() (p = what it returned)."""
    hx, top = p['head'][0], p['top']
    d.chord([P(hx - 82 * s), P(top - 34 * s), P(hx + 82 * s), P(top + 70 * s)], 180, 360, fill=col, outline=INK, width=P(6 * s))
    rrect(d, hx - 86 * s, top + 8 * s, hx + 86 * s, top + 34 * s, r=8, fill=(20, 24, 44), w=5 * s)
    d.chord([P(hx - 70 * s), P(top + 18 * s), P(hx + 70 * s), P(top + 58 * s)], 0, 180, fill=(20, 24, 40), outline=INK, width=P(5 * s))
    circ(d, hx, top + 2 * s, 11 * s, fill=badge, w=3 * s)

def wheel(d, x, y, s=1.0):
    """The bus's big flat steering wheel, seen from behind the driver at an angle. Drawn after her, below her chin."""
    d.ellipse([P(x - 150 * s), P(y - 52 * s), P(x + 150 * s), P(y + 52 * s)], outline=INK, width=P(30 * s))
    d.ellipse([P(x - 150 * s), P(y - 52 * s), P(x + 150 * s), P(y + 52 * s)], outline=(60, 64, 76), width=P(18 * s))
    line(d, [(x, y), (x, y + 60 * s)], 20 * s, INK)
    circ(d, x, y, 22 * s, fill=(60, 64, 76), w=6 * s)

def mia_driving(d, x, y, s, f, t, look=0):
    p = c.cast(d, 'mia', x, y, s=s, la=-40, ra=40, face=f, look=look, t=t)
    drv_cap(d, p, s)
    hx, hy = p['head']
    wheel(d, hx + 40 * s, hy + 84 * s + 190 * s, s * 0.95)
    return p

def stop_sign(d, x, y, on, t, size=46):
    """The red STOP REQUESTED sign over the windshield / aisle; glows when on."""
    w = c.tw('STOP REQUESTED', size) / 2 + 34
    if on:
        a = int(120 + 60 * math.sin(t * 9))
        d.ellipse([P(x - w - 60), P(y - 110), P(x + w + 60), P(y + 110)], fill=(255, 60, 50, a // 3))
    rrect(d, x - w, y - size * 0.9, x + w, y + size * 0.9, r=10, fill=(200, 30, 30) if on else (60, 20, 24), w=7)
    text(d, x, y, 'STOP REQUESTED', size, (255, 236, 220) if on else (110, 60, 60))

def monitor(d, x0, y0, x1, y1, t, woman=1.0, note=0.0, shake=0.0, stamp=True):
    """The bus camera screen: the back row in the camera's grey-green night picture, a ticking timestamp, REC dot.
    woman = 0..1 how solid she is (she fades in), note = 0..1 the note popping up, shake = head-shake amount."""
    rrect(d, x0 - 16, y0 - 16, x1 + 16, y1 + 16, r=14, fill=(18, 20, 26), w=8)
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=SCR)
    w, h = x1 - x0, y1 - y0
    # the aisle receding to the back bench
    cx = (x0 + x1) / 2
    c.poly(d, [(cx - w * 0.12, y0 + h * 0.62), (cx + w * 0.12, y0 + h * 0.62), (cx + w * 0.42, y1), (cx - w * 0.42, y1)], (46, 66, 60), 0)
    for k in range(5):  # back bench
        bx = cx + (k - 2) * w * 0.15
        rrect(d, bx - w * 0.065, y0 + h * 0.36, bx + w * 0.065, y0 + h * 0.6, r=6, fill=(84, 104, 96), outline=(20, 30, 28), w=3)
    rrect(d, cx - w * 0.4, y0 + h * 0.56, cx + w * 0.4, y0 + h * 0.66, r=4, fill=(70, 90, 82), outline=(20, 30, 28), w=3)
    for sx in (-1, 1):  # side seats and poles
        for k in range(2):
            bx = cx + sx * (w * 0.3 + k * w * 0.1); by = y0 + h * (0.62 + k * 0.17)
            rrect(d, bx - w * 0.06, by, bx + w * 0.06, by + h * 0.16, r=5, fill=(84, 104, 96), outline=(20, 30, 28), w=3)
        line(d, [(cx + sx * w * 0.2, y0), (cx + sx * w * 0.2, y1)], max(4, w * 0.012), (150, 160, 120))
    if woman > 0.05:  # she sits in the middle of the back row
        s = h / 900
        lean = shake * 30 * math.sin(t * 9)
        p = c.girl(d, cx, y0 + h * 0.64, s=s, la=-70 if note > 0.05 else -25, ra=70 if note > 0.05 else 25, face='flat', look=0, t=t, lean=lean, **CAMCOL)
        drv_cap(d, p, s, col=(70, 80, 76), badge=(170, 176, 150))
        if note > 0.05:  # held in front of her chest, below her chin
            chin = p['head'][1] + 84 * s * 0.95
            nw, nh = w * 0.3 * note, h * 0.13 * note; ny0 = chin + 8 * s
            rrect(d, cx - nw, ny0, cx + nw, ny0 + 2 * nh, r=4, fill=(226, 232, 222), outline=INK, w=3)
            if note > 0.6:
                fs = h * 0.05
                ctext(d, cx, ny0 + nh * 0.6, "DON'T STOP AT", fs, INK)
                ctext(d, cx, ny0 + nh * 1.35, 'MILL ROAD', fs * 1.2, INK)
    for k in range(int(h / 14)):  # scan lines
        yy = y0 + k * 14
        line(d, [(x0, yy), (x1, yy)], 2, (0, 0, 0, 40))
    if stamp:
        fs = max(18, h * 0.06)
        ctext(d, x0 + 14, y0 + fs * 0.9, f'CAM 2  02:17:{int(t) % 60:02d}', fs, (200, 214, 200), anchor='lm')
        if int(t * 2) % 2 == 0: circ(d, x1 - fs, y0 + fs * 0.9, fs * 0.4, fill=(230, 50, 40), w=0)

def mirror(d, x0, y0, x1, y1):
    """A frame around the top panel: the driver's rear-view mirror."""
    for k in range(3): rrect(d, x0 - k * 8, y0 - k * 8, x1 + k * 8, y1 + k * 8, r=60, fill=None, outline=(20, 22, 28), w=14)

def rain(d, t, x0, y0, x1, y1, n=70):
    for k in range(n):
        x = x0 + (k * 137 + t * 60) % (x1 - x0); y = y0 + (k * 263 + t * 1300) % (y1 - y0)
        line(d, [(x, y), (x + 8, y + 40)], 3, (200, 215, 230, 120))

def screen(d, x0, y0, x1, y1, t, k=0.0, face='flat', point=0.0, note=0.0, sit=True, stamp=True):
    """The camera screen with the woman STANDING in the aisle. k = 0..1 how far she has walked toward the camera
    (bigger, lower); point = 0..1 her right arm swinging up to point ahead; face 'smile' for Part 2's ending."""
    if sit:
        return monitor(d, x0, y0, x1, y1, t, woman=1.0, note=note, stamp=stamp)
    monitor(d, x0, y0, x1, y1, t, woman=0.0, stamp=False)
    w, h = x1 - x0, y1 - y0; cx = (x0 + x1) / 2 - w * 0.08 * k
    s = h / 900 * (1 + 0.6 * k)
    feet = y0 + h * (0.66 + 0.28 * k)
    p = c.girl(d, cx, feet, s=s, la=-20, ra=-20 + 140 * point, face=face, look=1 if point > 0.5 else 0, t=t, **CAMCOL)
    drv_cap(d, p, s, col=(70, 80, 76), badge=(170, 176, 150))
    # anything below the screen's bottom edge is cut off by the bezel
    for kk in range(int(h / 14)):
        yy = y0 + kk * 14
        line(d, [(x0, yy), (x1, yy)], 2, (0, 0, 0, 40))
    rrect(d, x0 - 16, y0 - 16, x1 + 16, y1 + 16, r=14, fill=None, outline=(18, 20, 26), w=8)
    if stamp:
        fs = max(18, h * 0.06)
        ctext(d, x0 + 14, y0 + fs * 0.9, f'CAM 2  02:2{int(t) // 60 % 10}:{int(t) % 60:02d}', fs, (200, 214, 200), anchor='lm')
        if int(t * 2) % 2 == 0: circ(d, x1 - fs, y0 + fs * 0.9, fs * 0.4, fill=(230, 50, 40), w=0)

def vest(d, p, s):
    """Orange high-vis vest over his hoodie, with two silver stripes (drawn after guy(); stays below the chin)."""
    hx, hy = p['head']; hr = 84 * s
    nx, ny = hx, hy + hr * 0.8; hipy = ny + 156 * s
    c.poly(d, [(nx - 44 * s, ny + 12 * s), (nx - 12 * s, ny + 12 * s), (nx - 10 * s, hipy), (nx - 34 * s, hipy)], VEST, 5 * s)
    c.poly(d, [(nx + 12 * s, ny + 12 * s), (nx + 44 * s, ny + 12 * s), (nx + 34 * s, hipy), (nx + 10 * s, hipy)], VEST, 5 * s)
    for f in (0.45, 0.75):
        yy = ny + 156 * s * f
        for sx in (-1, 1): line(d, [(nx + sx * 12 * s, yy), (nx + sx * 40 * s * (1 - f * 0.2), yy)], 9 * s, (220, 226, 232))

def radio(d, x, y, on, t):
    rrect(d, x - 130, y - 60, x + 130, y + 60, r=12, fill=(40, 42, 50), w=7)
    rrect(d, x - 110, y - 40, x + 10, y + 10, r=6, fill=(120, 200, 120) if on else (40, 70, 50), w=4)
    for k in range(4): line(d, [(x + 40, y - 34 + k * 18), (x + 110, y - 34 + k * 18)], 5, (90, 94, 104))
    circ(d, x - 80, y + 34, 12, fill=(200, 60, 50) if on and int(t * 6) % 2 else (90, 40, 40), w=4)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP
    if i == 0:
        # frame one (sound off): the mirror shows an EMPTY bus, the camera screen shows a woman in the back row; Mia between them
        mirror(d, 46, 80, 1034, 930)
        sign(d, 540, 840, 'MIRROR: EMPTY', 1.0 if t > pp[0] else 0.0, 54, (40, 44, 60), WHITE)
        monitor(d, 560, 1060, 1010, 1400, t, woman=1.0, note=min(1, pop(t, pp[0], 0.4)))
        if t > pp[0]: sign(d, 785, 1475, 'CAMERA 2', min(1, pop(t, pp[0])), 40, RED, WHITE)
        if t > pp[1]: starburst(d, 790, 1640, min(1, pop(t, pp[1])) * 0.7, '!?', YEL)
        mia_driving(d, 300, 1830, 1.15, f, t, look=1)
    elif i == 1:
        # top: past the shelter; the man jumps back, then pulls on an orange vest. bottom: Mia flooring it
        mx, my = M[0](800, 820)
        sign(d, mx, my, 'MILL ROAD', 0.62, 50, (40, 120, 80), WHITE)
        rain(d, t, 30, 70, 1050, 940)
        jump = min(1, pop(t, pp[1], 0.3)) if t > pp[1] else 0
        sx, sy = M[0](430 - 60 * jump, 1095)
        on = t > pp[2] + 0.35
        p = c.guy(d, sx, sy - 40 * jump * (1 - jump), s=0.9, la=-150 if t < pp[1] else (-60 if on else -30), ra=150 if t < pp[1] else (60 if on else 30),
                  face='o' if t > pp[1] else 'flat', t=t, **MAN)
        if on: vest(d, p, 0.9)
        if t > pp[1]: starburst(d, 250, 300, min(1, pop(t, pp[1])) * 0.7, 'WHOA!', YEL)
        if t > pp[3]: sign(d, 700, 560, 'BRIDGE CREW', min(1, pop(t, pp[3])), 50, VEST, INK)
        if t > pp[0]: starburst(d, 820, 1180, min(1, pop(t, pp[0])) * 0.8, 'VROOM!', YEL)
        mia_driving(d, 380, 1830, 1.2, f, t, look=-1 if t > pp[1] else 0)
    elif i == 2:
        # top: the camera screen, she stands and walks up the aisle toward the camera; bottom: the mirror, nobody
        k = min(1, max(0, (t - pp[1]) / max(0.5, pp[2] - pp[1]))) if t > pp[1] else 0
        mirror(d, 46, 80, 1034, 930)
        if t > pp[2]: sign(d, 540, 820, 'MIRROR: NOBODY', min(1, pop(t, pp[2])), 56, (40, 44, 60), WHITE)
        screen(d, 110, 1040, 970, 1690, t, k=k, sit=t < pp[0])
        if t > pp[0]: sign(d, 790, 1630, 'SHE STOOD UP', min(1, pop(t, pp[0])), 40, RED, WHITE)
    elif i == 3:
        # the screen up close: she is right behind the driver's seat and points ahead; Mia frozen at the wheel
        k = min(1, pop(t, pp[1], 0.4)) if t > pp[1] else 0
        screen(d, 90, 420, 990, 1180, t, k=1.0, point=k, face='flat', sit=False)
        if t > pp[2]:
            sign(d, 540, 1290, 'STRAIGHT AHEAD  >>>', min(1, pop(t, pp[2])), 52, RED, WHITE)
        mia_driving(d, 330, 1830, 1.1, f, t, look=0)
    elif i == 4:
        # the radio crackles: "Bus 40, stop! The Mill Road bridge is out!"
        on = t > pp[0]
        radio(d, 760, 1200, on, t)
        if on: starburst(d, 780, 980, min(1, pop(t, pp[0])) * 0.85, 'KSSHH!', YEL)
        if t > pp[1]: sign(d, 540, 700, 'BUS 40, STOP!', min(1, pop(t, pp[1])), 64, RED, WHITE)
        if t > pp[2]: sign(d, 540, 840, 'BRIDGE OUT', min(1, pop(t, pp[2])), 72, VEST, INK)
        mia_driving(d, 330, 1830, 1.15, f, t, look=1)
    else:
        # top: the man at Mill Road in his orange vest, waving, getting smaller behind; bottom: the woman on the screen, smiling
        mx, my = M[0](800, 820)
        sign(d, mx, my, 'MILL ROAD', 0.62, 50, (40, 120, 80), WHITE)
        rain(d, t, 30, 70, 1050, 940)
        wave = 25 * math.sin(t * 10)
        sx, sy = M[0](430, 1095)
        p = c.guy(d, sx, sy, s=0.9, la=-115 + wave, ra=115 - wave, face='worried', t=t, **MAN)
        vest(d, p, 0.9)
        sm = t > pp[1] - 0.15
        screen(d, 110, 1060, 970, 1700, t, k=1.0, point=0.0, face='smile' if sm else 'flat', sit=False)
        if sm: sign(d, 790, 1190, 'SHE SMILED', min(1, pop(t, pp[1])), 46, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, 1.2), (1, .5), (1, .95), (2, .3), (2, .9), (3, .6), (4, .5), (4, .95), (5, .5), (5, .99)])
