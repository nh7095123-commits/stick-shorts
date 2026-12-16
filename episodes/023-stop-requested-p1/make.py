"""Stop Requested, Part 1 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 1, ['SOMEONE PRESSED STOP.', 'MY BUS IS EMPTY.'], 'FOLLOW FOR PART 2', 1630
HOOK_Y = 960
SCENES = [
    [('creeped out', 'At 2:17 AM,'), ('creeped out', 'someone on my empty bus pressed STOP.')],
    [('nervous', 'I drive the last night bus.'), ('nervous', 'Nobody had got on all night.'), ('creeped out', 'Ding. Ding. Ding.')],
    [('dramatic whisper', 'My mirror showed empty seats.'), ('scared', 'But on my camera screen,'), ('scared', 'a woman sat in the back row.')],
    [('dramatic whisper', 'She held up a note:'), ('dramatic whisper', "DON'T STOP AT MILL ROAD.")],
    [('nervous', 'Mill Road was the next stop.'), ('scared', 'A man stood in the shelter,'), ('scared', 'waving me down with both arms.'),
     ('creeped out', 'And the woman on my screen shook her head.')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
CAPC = (34, 44, 80)  # driver's cap, navy
# the woman on the camera (the missing 2019 driver), in the camera's grey-green night picture
CAMCOL = dict(skin=(196, 206, 196), hair='bun', hair_col=(54, 62, 58), shirt=(120, 132, 126), bottom='pants', bottom_col=(70, 80, 76),
              pearls=False, clip=None)
SCR = (34, 52, 48)  # camera screen colour
MAN = dict(skin=(200, 150, 116), hair='buzz', hair_col=(30, 26, 24), shirt=(34, 34, 40), top='hoodie', pants=(40, 44, 56), mustache=True)

def panels(i, t, T):
    return [[(TOP, 'bus_aisle_night', (432, 520)), (BOT, 'bus_cab_night', (540, 1150))],
            [(ONE, 'bus_cab_night', (540, 960))],
            [(TOP, 'bus_aisle_night', (432, 700), (10, 20, 40, 70)), (BOT, 'speed', (24, 30, 44), (36, 42, 60))],
            [(ONE, 'speed', (24, 30, 44), (36, 42, 60))],
            [(TOP, 'bus_shelter_night', (540, 820)), (BOT, 'bus_cab_night', (540, 1150))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][6][0]],
            lambda: [g[1]['t0'], g[2]['words'][0][0], g[2]['words'][1][0], g[2]['words'][2][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0'], g[2]['words'][1][0]],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['words'][1][0], g[3]['words'][6][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(0.05, 'beep'), (pp[0], 'beep')], 1: lambda: [(pp[1], 'beep'), (pp[2], 'beep'), (pp[3], 'beep')],
            2: lambda: [(pp[1], 'whoosh')], 4: lambda: [(0.05, 'whoosh')]}.get(i, list)()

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

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP
    if i == 0:
        # frame one: the empty aisle with STOP REQUESTED glowing; below, Mia at the wheel and the camera screen showing a woman in the back row
        stop_sign(d, 540, 420, True, t)
        if t > pp[0]: starburst(d, 790, 560, min(1, pop(t, pp[0])), 'DING!', YEL)
        sign(d, 250, 640, '2:17 AM', min(1, pop(t, 0.05)), 56, (40, 44, 60), YEL)
        monitor(d, 600, 1075, 1010, 1375, t, woman=1.0)
        mia_driving(d, 330, 1830, 1.15, f, t, look=-1)
    elif i == 1:
        # Mia driving the empty road; the sign over the windshield dings three times
        on = t > pp[1] and int((t - pp[1]) * 6) % 2 == 0 or t > pp[3] + 0.3
        stop_sign(d, 540, 430, on or t < 0.4, t)
        sign(d, 540, 570, 'ROUTE 40  LAST BUS', min(1, pop(t, 0.05)), 46, (40, 110, 120), WHITE)
        if t > pp[0]: sign(d, 300, 710, 'PASSENGERS: 0', min(1, pop(t, pp[0])), 46, (40, 44, 60), YEL)
        for k, (x, y) in enumerate(((800, 640), (650, 820), (880, 900))):
            if t > pp[1 + k]: starburst(d, x, y, min(1, pop(t, pp[1 + k])) * 0.8, 'DING!', YEL)
        monitor(d, 700, 1070, 1000, 1260, t, woman=0.0)
        mia_driving(d, 330, 1790, 1.35, f, t, look=-1 if t > pp[1] else 0)
    elif i == 2:
        # top: the mirror, empty seats; bottom: the camera screen, a woman fades into the back row
        mirror(d, 46, 80, 1034, 930)
        sign(d, 540, 820, 'MIRROR: EMPTY', min(1, pop(t, pp[0])), 54, (40, 44, 60), WHITE)
        k = min(1, max(0, (t - pp[2] + 0.2) / 0.5))
        monitor(d, 110, 1070, 970, 1620, t, woman=k)
        if t > pp[1]: sign(d, 300, 1730, 'CAMERA 2', min(1, pop(t, pp[1])), 44, RED, WHITE)
        if t > pp[2]: starburst(d, 820, 1730, min(1, pop(t, pp[2])) * 0.75, '!?', YEL)
    elif i == 3:
        # close-up of the camera screen: she lifts a note
        k = min(1, pop(t, pp[0], 0.4))
        monitor(d, 80, 380, 1000, 1500, t, woman=1.0, note=k)
        if t > pp[1]: sign(d, 540, 1640, 'NEXT STOP: MILL ROAD', min(1, pop(t, pp[1])), 52, RED, WHITE)
    else:
        # top: the Mill Road shelter in the rain, a man in a black hoodie waving both arms; bottom: Mia, and the woman shaking her head
        mx, my = M[0](800, 820)
        sign(d, mx, my, 'MILL ROAD', 0.62, 50, (40, 120, 80), WHITE)
        rain(d, t, 30, 70, 1050, 940)  # behind the man, never across his face
        if t > pp[1]:
            wave = 25 * math.sin(t * 10)
            sx, sy = M[0](430, 1095)
            c.guy(d, sx, sy, s=0.9, la=-115 + wave, ra=115 - wave, face='flat', t=t, **MAN)
        if t > pp[0]: sign(d, 250, 870, 'NEXT STOP', min(1, pop(t, pp[0])), 46, (40, 44, 60), YEL)
        sh = 1.0 if t > g[3]['t0'] - 0.1 else 0.0
        monitor(d, 600, 1075, 1010, 1375, t, woman=1.0, shake=sh)
        if sh: sign(d, 805, 1470, 'NO.', min(1, pop(t, pp[2])), 52, RED, WHITE)
        mia_driving(d, 330, 1830, 1.15, f, t, look=1)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .6), (1, .5), (1, .95), (2, .3), (2, .9), (3, .3), (3, .9), (4, .3), (4, .7), (4, .99)])
