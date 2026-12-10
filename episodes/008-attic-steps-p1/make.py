"""The Footsteps in Grandma's Attic, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ["SOMEONE'S IN", "GRANDMA'S ATTIC"], 'FOLLOW FOR PART 2', 960
SCENES = [
    [('creeped out', "I'm staying at my grandma's for a month,"), ('creeped out', 'and every night at 2:14 A.M.,'),
     ('creeped out', 'someone walks across the attic.'), ('creeped out', 'Right above my bed.')],
    [('nervous', 'I told Grandma.'), ('nervous', "She didn't even look up from her crossword.")],
    [('serious', '"That attic\'s been locked for 30 years, dear."')],
    [('dramatic whisper', 'Night two,'), ('dramatic whisper', 'the footsteps came back,'), ('dramatic whisper', 'and this time, music.')],
    [('dramatic, amused', 'So on night three, I set a trap.'), ('dramatic, amused', 'I sprinkled flour on the attic stairs.')],
    [('gasps', 'In the morning,'), ('gasps', 'footprints.'), ('gasps', 'Going up.'), ('gasps', 'Never coming down.')],
    [('creeped out', 'And they were bunny slippers.'), ('creeped out', 'My bunny slippers.'), ('creeped out', 'Which were right next to my bed.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (8, 12, 40, 150)
WOOD, FLOUR, PINK = (150, 100, 62), (246, 244, 236), (250, 160, 190)

def panels(i, t, T):
    if i in (0, 3): return [(ONE, 'bedroom', (300, 1000), NIGHT, 1.25)]
    if i == 1: return [(ONE, 'speed', (250, 196, 140), (240, 182, 124))]
    if i == 2: return [(ONE, 'speed', (120, 80, 120), (136, 92, 136))]
    if i == 4: return [(ONE, 'attic_night', (540, 1100), (8, 12, 40, 90), 1.1)]
    if i == 5: return [(ONE, 'attic_night', (540, 1100), (255, 230, 170, 70), 1.1)]
    return [(TOP, 'speed', (40, 30, 50), (54, 40, 66)), (BOT, 'bedroom', (300, 1100), NIGHT, 1.2)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][4][0], g[3]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['words'][7][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][5][0]],
            lambda: [g[0]['t0'], g[2]['words'][3][0]],
            lambda: [g[0]['words'][7][0], g[1]['words'][2][0]],
            lambda: [g[1]['t0'], g[3]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0'], g[2]['words'][3][0]]][i]()

STEP_T = 0.55  # a footstep on the ceiling every this many seconds

def sfx(i, T):
    if i in (0, 3):
        steps = [(0.05 + STEP_T * k, 'step') for k in range(int(T['dur'] / STEP_T))]
        return steps + [(0.1, 'creak')] + ([(T['segs'][2]['t0'], 'creak')] if i == 0 else [])
    return []

# ---------- props ----------
def bed(d, t, cover=0.0):
    """Her bed in the foreground; cover 0..1 pulls the blanket up to her nose."""
    rrect(d, 40, 1420, 1040, 1520, r=20, fill=(120, 82, 56), w=8)  # headboard side rail
    rrect(d, 60, 1480 - 260 * cover, 1020, 1880, r=40, fill=(70, 90, 170), w=8)  # blanket
    for k in range(4): line(d, [(160 + 230 * k, 1520 - 250 * cover), (230 + 230 * k, 1700)], 6, (54, 72, 146))

def ceiling_steps(d, t, n0=0, y=430):
    """Dark footprint shadows walking across the ceiling, one every STEP_T seconds; old ones fade."""
    n = int(t / STEP_T) + 1
    for k in range(max(0, n - 4), n):
        x = 120 + (k * 150 + n0) % 900
        yy = y + (36 if k % 2 else -36)
        a = int(220 * (1 - (n - 1 - k) / 4))
        d.ellipse([P(x - 34), P(yy - 62), P(x + 34), P(yy + 62)], fill=(10, 8, 20, a), outline=(255, 226, 150, a), width=P(6))
        d.ellipse([P(x - 26), P(yy + 70), P(x + 26), P(yy + 110)], fill=(10, 8, 20, a), outline=(255, 226, 150, a), width=P(6))
        for j in range(5):  # dust falling from the step
            dt = t - k * STEP_T
            if 0 < dt < 1.2: circ(d, x - 40 + 20 * j, yy + 120 + dt * 300 + 30 * (j % 2), 6, fill=(235, 225, 200, int(200 * (1 - dt / 1.2))), outline=None, w=0)
        if k == n - 1 and t - k * STEP_T < 0.2:
            for s in (-1, 1): line(d, [(x + s * 60, yy - 10), (x + s * 100, yy - 30)], 8, (255, 240, 200))

def clock(d, x, y, k, t):
    if k <= 0.05: return
    rrect(d, x - 120 * k, y - 60 * k, x + 120 * k, y + 60 * k, r=14 * k, fill=(30, 30, 40), w=7)
    ctext(d, x, y, '2:14', 78 * k, (255, 60, 60) if int(t * 2) % 2 == 0 else (200, 40, 40))

def slipper(d, x, y, s=1.0, dirty=False):
    """A white bunny slipper seen from the side-top: sole, puffy body, two pink-lined ears, a dot eye."""
    d.ellipse([P(x - 80 * s), P(y - 26 * s), P(x + 80 * s), P(y + 26 * s)], fill=(220, 220, 225), outline=INK, width=P(6 * s))
    d.ellipse([P(x - 74 * s), P(y - 70 * s), P(x + 60 * s), P(y + 14 * s)], fill=WHITE, outline=INK, width=P(6 * s))
    for ex, rot in ((28, -0.35), (52, 0.1)):
        bx, by = x + ex * s, y - 60 * s
        tip = (bx + 70 * math.sin(rot) * s, by - 80 * s)
        c.poly(d, [(bx - 14 * s, by), tip, (bx + 14 * s, by)], WHITE, 5 * s)
        c.poly(d, [(bx - 6 * s, by - 6 * s), (tip[0] * 0.8 + bx * 0.2, tip[1] * 0.8 + by * 0.2), (bx + 6 * s, by - 6 * s)], PINK, 0, None)
    circ(d, x + 46 * s, y - 34 * s, 7 * s, fill=INK, outline=None, w=0)
    circ(d, x + 64 * s, y - 20 * s, 8 * s, fill=PINK, outline=None, w=0)

def print_(d, x, y, s=1.0, k=1.0, col=(150, 140, 130)):
    """A bunny-slipper footprint in flour: a fat sole and two ear smudges at the toe."""
    if k <= 0.05: return
    s *= k
    d.ellipse([P(x - 30 * s), P(y - 52 * s), P(x + 30 * s), P(y + 52 * s)], fill=col)
    for ex in (-14, 14): d.ellipse([P(x + ex * s - 8 * s), P(y - 98 * s), P(x + ex * s + 8 * s), P(y - 56 * s)], fill=col)

TREADS = 7
def tread(j):
    """Front-on attic stairs narrowing upward to the locked door: (y top, half width) of tread j (0 = bottom)."""
    return 1640 - j * 128, 420 - j * 34

def stairs(d, t, flour=0.0, prints=0, door=True):
    for j in range(TREADS - 1, -1, -1):
        y, hw = tread(j)
        col = tuple(int(a + (b - a) * min(1, max(0, flour * TREADS - j))) for a, b in zip(WOOD, FLOUR))
        c.poly(d, [(540 - hw, y), (540 + hw, y), (540 + hw + 20, y + 56), (540 - hw - 20, y + 56)], col, 6)
        c.poly(d, [(540 - hw - 20, y + 56), (540 + hw + 20, y + 56), (540 + hw + 20, y + 128), (540 - hw - 20, y + 128)], (110, 72, 44), 6)
    if door:
        y, hw = tread(TREADS)
        rrect(d, 540 - 150, y - 300, 540 + 150, y + 60, r=10, fill=(96, 62, 40), w=8)
        circ(d, 540 + 100, y - 110, 14, fill=YEL, w=5)
        lock(d, 540, y - 150, 1)
    for j in range(min(prints, TREADS)):
        y, hw = tread(j)
        print_(d, 540 + (-80 if j % 2 else 80), y + 30, 0.6, min(1, (prints - j) * 3))

def lock(d, x, y, k):
    if k <= 0.05: return
    d.arc([P(x - 36 * k), P(y - 80 * k), P(x + 36 * k), P(y - 10 * k)], 180, 360, fill=INK, width=P(14 * k))
    rrect(d, x - 52 * k, y - 40 * k, x + 52 * k, y + 50 * k, r=10 * k, fill=(220, 180, 60), w=7 * k)
    circ(d, x, y + 4 * k, 9 * k, fill=INK, outline=None, w=0)

def note(d, x, y, k, t):
    """A music note drifting down."""
    if k <= 0.05: return
    x += 30 * math.sin(t * 3 + x)
    circ(d, x, y, 22 * k, fill=YEL, w=6)
    line(d, [(x + 20 * k, y), (x + 20 * k, y - 80 * k), (x + 50 * k, y - 60 * k)], 9 * k, INK)

def crossword(d, x, y, t, writing):
    rrect(d, x - 150, y - 100, x + 150, y + 100, r=6, fill=WHITE, w=6)
    for k in range(1, 6): line(d, [(x - 150 + 50 * k, y - 100), (x - 150 + 50 * k, y + 100)], 3, (120, 120, 130))
    for k in range(1, 4): line(d, [(x - 150, y - 100 + 50 * k), (x + 150, y - 100 + 50 * k)], 3, (120, 120, 130))
    for cx, cy in ((0, 0), (2, 1), (4, 2), (1, 3)): d.rectangle([P(x - 150 + 50 * cx), P(y - 100 + 50 * cy), P(x - 100 + 50 * cx), P(y - 50 + 50 * cy)], fill=INK)
    if writing:
        px = x - 40 + 30 * math.sin(t * 9); py = y + 10 + 10 * math.cos(t * 13)
        line(d, [(px, py), (px + 50, py - 90)], 12, (40, 80, 200))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # frame one: she bolts upright in bed as footsteps creak across the ceiling
        up = min(1, t / 0.35)
        ceiling_steps(d, t)
        starburst(d, 840, 1130, min(1, pop(t, 0.05)) * (1 if t < 1.6 else 0), 'CREAK!')
        if t > 1.7: starburst(d, 250, 640, min(1, pop(t, g[2]['t0'])) * 0.8, 'CREAK!')
        clock(d, 830, 1230, min(1, pop(t, pp[0])), t)
        c.cast(d, 'zoe', 440, 1600 + 160 * (1 - up), s=1.5, la=-30 - 20 * up, ra=-150 if t > pp[1] - 0.3 else 30, look=0,
               face='scared' if t < 2 else f, t=t, pj=True)
        bed(d, t)
        slipper(d, 120, 1690, 0.75); slipper(d, 270, 1700, 0.75)
    elif i == 1:
        rrect(d, 60, 1330, 1020, 1400, r=10, fill=(170, 116, 70), w=8)  # kitchen table edge
        c.cast(d, 'rose', 700, 1500, s=1.15, la=-40, ra=-70 + 8 * math.sin(t * 9), look=0, face='flat', t=t)
        rrect(d, 60, 1380, 1020, 1716, r=0, fill=(150, 100, 60), w=8)  # table front hides her legs
        crossword(d, 700, 1500, t, True)
        c.cast(d, 'zoe', 260, 1700, s=1.15, la=-120, ra=-60, look=1, face=f, t=t)
        if t > pp[1]: ctext(d, 700, 640, '...', 140 * min(1, pop(t, pp[1])), INK, stroke=4, sc=WHITE)
    elif i == 2:
        # close on Grandma; a padlock and 30 YEARS pop beside her
        c.cast(d, 'rose', 600, 1780, s=1.9, la=-25, ra=25, look=-1, face='smug' if t > pp[1] else 'flat', t=t)
        lock(d, 230, 620, min(1, pop(t, pp[0])) * 1.6)
        sign(d, 280, 880, '30 YEARS', min(1, pop(t, pp[1])), 60, INK, YEL)
    elif i == 3:
        # under the blanket up to her nose; the steps again, then music notes drift down
        ceiling_steps(d, t, n0=450)
        c.cast(d, 'zoe', 540, 1730, s=1.35, la=-150, ra=150, look=0, face=f, t=t, pj=True)
        bed(d, t, cover=0.25)
        if t > pp[1]:
            for k in range(5):
                tt = t - pp[1] - k * 0.35
                if tt > 0: note(d, 160 + 190 * k, 560 + (tt * 160) % 500, min(1, tt / 0.2), t)
            starburst(d, 820, 1000, min(1, pop(t, pp[1])) * 0.7, 'LA LA?')
    elif i == 4:
        flour = min(1, max(0, (t - g[1]['words'][1][0]) / 1.6))
        stairs(d, t, flour=flour)
        p = c.cast(d, 'zoe', 200, 1716, s=1.15, la=-20, ra=-80 + 12 * math.sin(t * 14) * (flour > 0), look=1, face=f, t=t, pj=True)
        bx, by = p['rh'][0] + 50, p['rh'][1]  # bag held out to the side, clear of her face
        c.poly(d, [(bx - 40, by - 70), (bx + 40, by - 70), (bx + 50, by + 40), (bx - 50, by + 40)], WHITE, 6)  # flour bag
        ctext(d, bx, by - 14, 'FLOUR', 26, INK)
        if 0 < flour < 1:
            for k in range(14):
                fx = bx + 60 + (k * 53 + t * 400) % 300; fy = by + (k * 97 + t * 700) % 260
                circ(d, fx, fy, 8, fill=WHITE, outline=None, w=0)
        starburst(d, 820, 720, min(1, pop(t, pp[0])) * 0.8, 'TRAP!')
    elif i == 5:
        n = 0 if t < pp[0] else min(TREADS, 1 + int((t - pp[0]) / 0.3))
        stairs(d, t, flour=1, prints=n)
        if t > g[2]['t0']:
            k = min(1, pop(t, g[2]['t0']))
            c.poly(d, [(910, 900 + 200 * (1 - k)), (980, 1000), (940, 1000), (940, 1250), (880, 1250), (880, 1000), (840, 1000)], (60, 190, 90), 6)
        if t > pp[1]:  # never coming down: a red X over a down arrow
            k = min(1, pop(t, pp[1]))
            c.poly(d, [(150, 1060), (210, 1060), (210, 1250), (250, 1250), (180, 1330), (110, 1250), (150, 1250)], (200, 200, 210), 6)
            line(d, [(100, 1080), (260, 1320)], 22 * k, RED); line(d, [(260, 1080), (100, 1320)], 22 * k, RED)
        c.cast(d, 'zoe', 860, 1716, s=1.0, la=-140, ra=-150, look=-1, face=f, t=t, pj=True)
    else:
        # top: one print, close, the bunny ears plain to see; bottom: her slippers right by her bed, clean
        rrect(d, 120, 300, 960, 940, r=20, fill=FLOUR, w=0, outline=None)
        print_(d, 540, 680, 3.2, min(1, pop(t, pp[0], 0.4)))
        rrect(d, 560, 1380, 1040, 1720, r=40, fill=(70, 90, 170), w=8)  # her bed, right side
        rrect(d, 600, 1330, 1000, 1420, r=30, fill=WHITE, w=7)  # pillow
        k = min(1, pop(t, pp[1]))
        if k > 0.05:
            slipper(d, 380, 1650, 1.1 * k); slipper(d, 480, 1690, 1.1 * k)
        c.cast(d, 'zoe', 170, 1716, s=0.95, la=-30, ra=-60 if t > pp[2] else 20, look=1, face='scared' if t > pp[2] else f, t=t, pj=True)
        if t > pp[2]: starburst(d, 800, 1180, min(1, pop(t, pp[2])) * 0.85, 'MINE?!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .1), (0, .5), (0, .9), (1, .7), (2, .8), (3, .8), (4, .7), (5, .9), (6, .3), (6, .9)])
