"""The Footprints in the Snow, Part 3, the ending (comic style, left open). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name):
    sp = importlib.util.spec_from_file_location(name, f'{HERE}/../015-snow-footprints-{name}/make.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
p1, p2 = _load('p1'), _load('p2')
phone, PRINT, wet_print, COAT, COATP = p1.phone, p1.PRINT, p2.wet_print, p1.COAT, p1.COATP

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.8  # tail: the comment prompt
PART, HOOK, END_CARD, END_Y = 3, ['SOMEONE LIVED', 'IN MY WALL'], 'WHO WAS IN THE WALL?', 700
SCENES = [
    [('dramatic whisper', 'So wet footprints had walked through my locked front door, right past me, to my basement.')],
    [('nervous', 'I went down with my phone light.'), ('nervous', 'The prints crossed the floor and stopped at the back wall.')],
    [('creeped out', 'I knocked.'), ('creeped out', 'It was hollow.')],
    [('gasps', 'Behind a loose panel was a tiny room.'), ('gasps', 'A chair.'), ('gasps', 'A little heater, still warm.')],
    [('gasps', 'And a pair of snow boots.'), ('gasps', 'Still wet.'), ('gasps', 'My size.')],
    [('scared', 'On the wall, a calendar.'), ('scared', 'Every day of December crossed off.'), ('scared', 'Up to tomorrow.')],
    [('dramatic whisper', 'This morning, for the first time, the footprints went the other way.'), ('dramatic whisper', 'Away from my house.'),
     ('dramatic whisper', "Straight to my neighbor's door.")],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT, DARK = (8, 12, 40, 150), ((34, 30, 48), (40, 36, 56))
MORNING = (255, 226, 200, 40)
BOOT, PLANK = (44, 44, 56), (74, 54, 42)
TODAY = 12  # the calendar is crossed off through the 13th: tomorrow

def panels(i, t, T):
    if i in (0, 3): return [(ONE, 'basement', (540, 1100))]
    if i == 1: return [(ONE, 'basement', (540, 1200))]
    if i == 2: return [(TOP, 'basement', (540, 760), None, 1.6), (BOT, 'speed', *DARK)]
    if i == 4: return [(TOP, 'speed', (40, 30, 26), (50, 38, 32)), (BOT, 'speed', *DARK)]
    if i == 5: return [(ONE, 'speed', (40, 30, 26), (50, 38, 32))]
    return [(ONE, 'snow_house_night', (540, 1200), MORNING)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][2][0]],
            lambda: [g[1]['words'][1][0], g[1]['words'][6][0]],
            lambda: [g[0]['t0'], g[1]['words'][2][0]],
            lambda: [g[0]['words'][5][0], g[1]['words'][1][0], g[2]['words'][2][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][4][0], g[1]['words'][5][0], g[2]['words'][2][0]],
            lambda: [g[0]['words'][9][0], g[2]['words'][3][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[0], 'step'), (pp[0] + 0.25, 'step')], 3: lambda: [(pp[0], 'creak')], 5: lambda: [(pp[2], 'beep')],
            6: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def calendar(d, x, y, s, crossed, t=0, k13=1.0):
    """A paper December calendar: red header, a 7x5 grid, red X through day 1..crossed (13 ringed when it pops)."""
    w, h = 300 * s, 300 * s
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=6 * s, fill=(244, 240, 228), w=5 * s)
    d.rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y - h / 2 + 56 * s)], fill=(200, 50, 50), outline=INK, width=P(5 * s))
    ctext(d, x, y - h / 2 + 28 * s, 'DECEMBER', int(34 * s), WHITE)
    cw, ch = w / 7, (h - 66 * s) / 5
    for n in range(1, 32):
        col, row = (n - 1) % 7, (n - 1) // 7
        cx, cy = x - w / 2 + cw * (col + 0.5), y - h / 2 + 62 * s + ch * (row + 0.5)
        ctext(d, cx, cy, str(n), int(20 * s), (90, 90, 100))
        if n <= crossed:
            kk = (k13 if n == crossed else 1) * 0.6
            line(d, [(cx - cw * 0.36 * kk, cy - ch * 0.36 * kk), (cx + cw * 0.36 * kk, cy + ch * 0.36 * kk)], 5 * s, RED)
            line(d, [(cx + cw * 0.36 * kk, cy - ch * 0.36 * kk), (cx - cw * 0.36 * kk, cy + ch * 0.36 * kk)], 5 * s, RED)

def boot(d, x, y, s, flip=False):
    """One snow boot standing, toe to the right (or left), snow on its cuff, a puddle under it."""
    f = -1 if flip else 1
    d.ellipse([P(x - 90 * s), P(y - 10 * s), P(x + 110 * s), P(y + 24 * s)], fill=(22, 40, 86))  # puddle
    c.poly(d, [(x - 40 * s * f, y - 170 * s), (x + 30 * s * f, y - 170 * s), (x + 30 * s * f, y - 50 * s), (x + 90 * s * f, y - 30 * s),
               (x + 90 * s * f, y), (x - 45 * s * f, y)], BOOT, 6 * s)
    rrect(d, min(x - 52 * s * f, x + 42 * s * f), y - 196 * s, max(x - 52 * s * f, x + 42 * s * f), y - 160 * s, r=14 * s, fill=(236, 240, 248), w=5 * s)
    line(d, [(x - 45 * s * f, y - 8 * s), (x + 90 * s * f, y - 8 * s)], 8 * s, (90, 90, 104))  # sole
    circ(d, x + 20 * s * f, y - 120 * s, 7 * s, fill=(200, 228, 255), outline=None, w=0)  # wet shine

def chair(d, x, y, s):
    for lx in (-50, 50): line(d, [(x + lx * s, y - 120 * s), (x + lx * s, y)], 10 * s, (110, 80, 54))
    rrect(d, x - 64 * s, y - 140 * s, x + 64 * s, y - 116 * s, r=6 * s, fill=(140, 100, 66), w=6 * s)
    rrect(d, x - 56 * s, y - 300 * s, x + 56 * s, y - 220 * s, r=10 * s, fill=(140, 100, 66), w=6 * s)
    for lx in (-46, 46): line(d, [(x + lx * s, y - 230 * s), (x + lx * s, y - 140 * s)], 9 * s, (110, 80, 54))

def heater(d, x, y, s, t, on=True):
    if on: circ(d, x, y - 80 * s, 120 * s, fill=(255, 150, 60, 70), outline=None, w=0)
    rrect(d, x - 60 * s, y - 160 * s, x + 60 * s, y, r=14 * s, fill=(190, 190, 196), w=6 * s)
    for k in range(4):
        gl = (255, 120 + 40 * ((int(t * 4) + k) % 2), 40) if on else (90, 90, 96)
        line(d, [(x - 40 * s, y - 130 * s + k * 28 * s), (x + 40 * s, y - 130 * s + k * 28 * s)], 9 * s, gl)

def hidden_room(d, x0, y0, x1, y1, t, show=(1, 1, 1, 1, 1)):
    """The tiny room behind the basement panel. show = (room, chair, heater, boots, calendar) pop factors 0..1."""
    room, kc, kh, kb, kcal = show
    if room <= 0.05: return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * room, (y1 - y0) * room
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    rrect(d, x0 - 18, y0 - 18, x1 + 18, y1 + 18, r=4, fill=(150, 112, 78), w=8)  # the pried-open panel frame
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(52, 38, 32))
    for k in range(1, 8): line(d, [(x0 + w * k / 8, y0), (x0 + w * k / 8, y1 - h * 0.2)], 4, PLANK)
    d.rectangle([P(x0), P(y1 - h * 0.2), P(x1), P(y1)], fill=(68, 52, 44))
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], outline=INK, width=P(8))
    if room < 0.98: return
    if kcal > 0.05: calendar(d, cx, y0 + h * 0.27, 1.25 * kcal, crossed=TODAY + 1)
    if kc > 0.05: chair(d, x0 + w * 0.17, y1 - h * 0.06, 1.25 * kc)
    if kh > 0.05: heater(d, x1 - w * 0.15, y1 - h * 0.06, 1.2 * kh, t)
    if kb > 0.05:
        boot(d, cx - 70, y1 - h * 0.05, 1.0 * kb); boot(d, cx + 80, y1 - h * 0.05, 1.0 * kb)

def snow_print(d, x, y, s, left):
    """A dark boot print in the snow, toe toward us: walking away from the house."""
    dx = -4 * s if left else 4 * s
    rrect(d, x - 20 * s + dx, y - 4 * s, x + 20 * s + dx, y + 34 * s, r=18 * s, fill=PRINT, outline=None, w=0)
    rrect(d, x - 15 * s, y - 30 * s, x + 15 * s, y - 9 * s, r=8 * s, fill=PRINT, outline=None, w=0)

def fist(d, x, y, k):
    """Her fist knocking on the wall, from the bottom right."""
    line(d, [(1060, y + 300), (x + 40, y + 40)], 64, (150, 130, 200))  # pyjama sleeve
    line(d, [(1060, y + 300), (x + 40, y + 40)], 50, (196, 176, 236))
    circ(d, x, y, 62 * k, fill=WHITE, w=9)
    for j in range(3): line(d, [(x - 30 + j * 26, y - 36), (x - 30 + j * 26, y - 10)], 5, INK)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the room hidden in her basement wall, heater on, wet boots, the calendar; Mia shining her phone in
        hidden_room(d, 70, 960, 800, 1720, t)
        p = c.cast(d, 'mia', 930, 1810, s=1.05, la=-20, ra=-35, look=-1, face='scared', t=t, pj=True)
        phone(d, p['rh'])
    elif i == 1:
        # down the stairs with her phone light; the wet prints cross the concrete and stop dead at the back wall
        wx, wy = c.MAP[0](560, 945)
        n = 8
        for j in range(n):
            u = j / (n - 1)
            sc = 2.2 * (1 - u) + 0.8 * u
            x, y = 360 + (wx - 360) * u + (-26 if j % 2 else 26) * sc, 1720 + (wy + 30 - 1720) * u
            wet_print(d, x, y, sc, j % 2 == 0)
        p = c.cast(d, 'mia', 170, 1800, s=1.1, la=-20, ra=-35, look=1, face=f, t=t, pj=True)
        phone(d, p['rh'])
        if t > pp[1]: sign(d, wx, wy - 220, 'THEY JUST STOP', min(1, pop(t, pp[1])), 52, RED, WHITE)
    elif i == 2:
        # top: her fist knocks on the wood-panelled wall; bottom: Mia, listening
        k = 1 - 0.15 * (abs(math.sin((t - pp[0]) * 14)) if pp[0] < t < pp[0] + 0.6 else 0)
        fist(d, 520, 560, k)
        if t > pp[0]: starburst(d, 800, 470, min(1, pop(t, pp[0])) * 0.75, 'KNOCK')
        if t > pp[1]: sign(d, 540, 860, 'HOLLOW', min(1, pop(t, pp[1])), 60, YEL, INK)
        c.cast(d, 'mia', 540, 1845, s=1.6, la=-20, ra=-20, look=0, face=f, t=t, pj=True)
    elif i == 3:
        # the panel comes off: the tiny room, then its chair, then the warm heater, one by one
        k0, k1, k2 = (min(1, pop(t, p, 0.35)) if t > p else 0 for p in pp)
        hidden_room(d, 70, 960, 800, 1720, t, show=(k0, k1, k2, 0, 0))
        p = c.cast(d, 'mia', 930, 1810, s=1.05, la=-20, ra=-35, look=-1, face=f, t=t, pj=True)
        phone(d, p['rh'])
        if t > pp[2]: sign(d, 460, 860, 'STILL WARM', min(1, pop(t, pp[2])), 50, RED, WHITE)
    elif i == 4:
        # top: the boots, close up, dripping; bottom: Mia looks down at her own feet
        k = min(1, pop(t, pp[0], 0.35)) if t > pp[0] else 0
        if k > 0.05:
            boot(d, 420, 880, 2.0 * k); boot(d, 700, 880, 2.0 * k)
            for j in range(3):
                yy = 520 + ((t * 300 + j * 120) % 360)
                circ(d, 560 + j * 70, yy, 9, fill=(120, 170, 230), w=3)
        if t > pp[1]: sign(d, 820, 400, 'STILL WET', min(1, pop(t, pp[1])), 52, RED, WHITE)
        c.cast(d, 'mia', 540, 1845, s=1.6, la=-20, ra=-20, look=0, face=f, t=t, pj=True)
        if t > pp[2]: sign(d, 540, 1150, 'MY SIZE', min(1, pop(t, pp[2])), 60, YEL, INK)
    elif i == 5:
        # the calendar, close: Xs run through December, up to tomorrow
        n = 0 if t < pp[1] else min(TODAY, 1 + int((t - pp[1]) / 0.12))
        if t > pp[2]: n = TODAY + 1
        calendar(d, 540, 1060, 2.7 * min(1, pop(t, -0.1, 0.35)), crossed=n,
                 k13=min(1, pop(t, pp[2])) if t > pp[2] else 1)
        if t > pp[2]:
            # ring tomorrow (13th: col 6, row 2 of the 2.7x grid)
            s = 2.7; w, h = 300 * s, 300 * s; cw, ch = w / 7, (h - 66 * s) / 5
            circ(d, 540 - w / 2 + cw * 5.5, 1060 - h / 2 + 62 * s + ch * 1.5, 70 * min(1, pop(t, pp[2])), fill=None, outline=RED, w=10)
            sign(d, 540, 1560, 'TOMORROW', min(1, pop(t, pp[2])), 64, RED, WHITE)
    else:
        # morning: a fresh trail leads away from her door, across the yard, out toward the house next door
        n = 11
        k = n if t > pp[0] else 0
        for j in range(k):
            u = j / (n - 1)
            sc = 0.55 * (1 - u) + 1.7 * u
            bx, by = 540 + 400 * u ** 1.3, 1130 + 560 * u
            x, y = c.MAP[0](bx + (-24 if j % 2 else 24) * sc, by)
            snow_print(d, x, y, sc, j % 2 == 0)
        x, y = c.MAP[0](540, 1100)
        c.cast(d, 'mia', x, y, s=0.62, la=-20, ra=-40, look=1, face=f, t=t, shirt=COAT, bottom='pants', bottom_col=COATP)
        if t > pp[1]: sign(d, 820, 1250, "NEIGHBOR'S  >", min(1, pop(t, pp[1])), 50, YEL, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .1), (1, .9), (2, .9), (3, .95), (4, .9), (5, .5), (5, .95), (6, .5), (6, .98)])
