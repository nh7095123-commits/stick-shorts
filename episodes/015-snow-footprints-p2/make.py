"""The Footprints in the Snow, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ['WET FOOTPRINTS', 'IN MY HALLWAY'], 'FOLLOW FOR PART 3', 760
SCENES = [
    [('dramatic whisper', 'So at 4:12 AM, invisible footprints walked through the snow to my front door, and rang my doorbell.')],
    [('nervous', "I didn't open it."), ('nervous', 'I looked through the peephole.'), ('nervous', 'Nothing. Just snow.')],
    [('creeped out', 'Then I heard dripping.'), ('creeped out', 'Behind me.')],
    [('gasps', 'There were wet boot prints on my hallway floor.'), ('gasps', 'Coming from my front door.'), ('gasps', 'Which was still locked.')],
    [('scared', 'They went right past me, down the hall, to my basement door.')],
    [('dramatic whisper', 'The one I always keep bolted.'), ('dramatic whisper', 'The bolt was open.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
DARK = ((34, 30, 48), (40, 36, 56))
WET, SHINE = (22, 40, 86), (200, 228, 255)
FRONT, BASEMENT, BRASS, IRON = (60, 104, 170), (86, 60, 44), (214, 170, 70), (30, 30, 34)
PEEP = (8, 12, 40, 120)

def panels(i, t, T):
    if i == 1: return [(TOP, 'speed', *DARK), (BOT, 'snow_house_night', (560, 1050), PEEP, 1.5)]
    if i == 2: return [(ONE, 'speed', *DARK)]
    if i == 5: return [(TOP, 'speed', *DARK), (BOT, 'speed', *DARK)]
    return [(ONE, 'speed', *DARK)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][5][0], g[0]['words'][15][0]],
            lambda: [g[1]['words'][4][0], g[2]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[0]['words'][3][0], g[2]['words'][3][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][11][0]],
            lambda: [g[0]['words'][5][0], g[1]['words'][3][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[1], 'beep')], 2: lambda: [(pp[0], 'splash'), (pp[0] + 0.9, 'splash')], 4: lambda: [(pp[0], 'step'), (pp[0] + 0.7, 'step')],
            5: lambda: [(pp[1], 'creak')]}.get(i, list)()

# ---------- props ----------
def bolt(d, x, y, s, locked):
    """A sliding door bolt: a plate on the door, a bar that shoots into a keeper on the frame when locked."""
    col = IRON
    rrect(d, x - 60 * s, y - 22 * s, x + 30 * s, y + 22 * s, r=6 * s, fill=col, w=5 * s)
    bx = x + (50 if locked else -10) * s
    rrect(d, x - 40 * s, y - 9 * s, bx, y + 9 * s, r=4 * s, fill=(110, 110, 118), w=4 * s)
    circ(d, x - 20 * s, y - 24 * s, 9 * s, fill=(110, 110, 118), w=4 * s)  # the knob
    rrect(d, x + 44 * s, y - 20 * s, x + 70 * s, y + 20 * s, r=4 * s, fill=col, w=5 * s)  # keeper on the frame

def door(d, x0, y0, x1, y1, kind, locked=True):
    """A closed interior door: the blue front door (brass bolt, peephole) or the dark basement door (iron bolt)."""
    rrect(d, x0 - 14, y0 - 14, x1 + 14, y1, r=6, fill=(220, 214, 200), w=6)  # frame
    rrect(d, x0, y0, x1, y1, r=4, fill=FRONT if kind == 'front' else BASEMENT, w=6)
    w, h = x1 - x0, y1 - y0
    for (a, b) in ((0.12, 0.08), (0.12, 0.55)):
        rrect(d, x0 + w * a, y0 + h * b, x1 - w * a, y0 + h * (b + 0.37), r=4, fill=None, w=4)
    s = w / 320
    if kind == 'front':
        circ(d, x0 + w / 2, y0 + h * 0.3, 10 * s, fill=(20, 20, 24), w=4 * s)  # peephole
        circ(d, x1 - w * 0.14, y0 + h * 0.55, 16 * s, fill=BRASS, w=4 * s)  # knob
        bolt(d, x1 - w * 0.2, y0 + h * 0.45, s, locked)
    else:
        circ(d, x1 - w * 0.14, y0 + h * 0.55, 16 * s, fill=(150, 150, 156), w=4 * s)
        bolt(d, x1 - w * 0.2, y0 + h * 0.42, s, locked)

def hallway(d, box, kind, locked=True):
    """Her narrow hallway at night, seen down its length; at the far end, the front door or the basement door."""
    x0, y0, x1, y1 = box
    fx0, fx1 = x0 + (x1 - x0) * 0.32, x1 - (x1 - x0) * 0.32
    fy0, fy1 = y0 + (y1 - y0) * 0.22, y0 + (y1 - y0) * 0.6
    c.poly(d, [(x0, y0), (x1, y0), (fx1, fy0), (fx0, fy0)], (52, 50, 70), 6)  # ceiling
    c.poly(d, [(x0, y0), (fx0, fy0), (fx0, fy1), (x0, y1)], (88, 82, 116), 6)  # left wall
    c.poly(d, [(x1, y0), (fx1, fy0), (fx1, fy1), (x1, y1)], (78, 72, 104), 6)  # right wall
    c.poly(d, [(x0, y1), (fx0, fy1), (fx1, fy1), (x1, y1)], (112, 80, 58), 6)  # wooden floor
    for k in range(1, 6):
        u = k / 6
        line(d, [(fx0 + (fx1 - fx0) * u, fy1), (x0 + (x1 - x0) * u, y1)], 4, (90, 62, 44))
    d.rectangle([P(fx0), P(fy0), P(fx1), P(fy1)], fill=(96, 90, 126), outline=INK, width=P(6))  # far wall
    dw = (fx1 - fx0) * 0.62
    door(d, (fx0 + fx1) / 2 - dw / 2, fy0 + (fy1 - fy0) * 0.12, (fx0 + fx1) / 2 + dw / 2, fy1, kind, locked)
    # a picture frame and a coat hook on the walls, so it reads as her home
    c.poly(d, [(x0 + 80, y0 + 420), (x0 + 210, y0 + 470), (x0 + 210, y0 + 640), (x0 + 80, y0 + 650)], (200, 170, 110), 6)
    c.poly(d, [(x0 + 100, y0 + 450), (x0 + 190, y0 + 486), (x0 + 190, y0 + 620), (x0 + 100, y0 + 626)], (120, 150, 170), 4)
    return (fx0, fy0, fx1, fy1)

def wet_print(d, x, y, s, left, toward=False):
    """A wet boot print on the floorboards, with a shine and a drop: toe away from us, or toward us (toward=True)."""
    f = -1 if toward else 1
    dx = -4 * s if left else 4 * s
    rrect(d, x - 20 * s + dx, y - 34 * s * f if f > 0 else y - 4 * s, x + 20 * s + dx, y + 4 * s if f > 0 else y + 34 * s, r=18 * s, fill=WET, outline=None, w=0)
    hy0, hy1 = (y + 9 * s, y + 30 * s) if f > 0 else (y - 30 * s, y - 9 * s)
    rrect(d, x - 15 * s, hy0, x + 15 * s, hy1, r=8 * s, fill=WET, outline=None, w=0)
    d.ellipse([P(x - 10 * s + dx), P(y - 18 * s * f - 5 * s), P(x + 2 * s + dx), P(y - 18 * s * f + 3 * s)], fill=SHINE)
    circ(d, x + 30 * s, y + 6 * s, 4 * s, fill=WET, outline=None, w=0)

def hall_trail(d, far, near_y, k, toward=False, last_pop=1.0, n=9, xc=540):
    """k wet prints from the near end of the hall (bottom) to the far door. toward=True: they come from the far door at us."""
    fx0, fy0, fx1, fy1 = far
    for j in range(min(k, n)):
        jj = (n - 1 - j) if toward else j  # toward: the first print is at the far door
        u = (jj / (n - 1)) ** 0.8
        sc = 2.8 * (1 - u) + 0.55 * u
        if j == k - 1: sc *= last_pop
        if sc < 0.05: continue
        y = near_y + (fy1 + 20 - near_y) * u
        wet_print(d, xc + (-30 if jj % 2 == 0 else 30) * sc, y, sc, jj % 2 == 0, toward)

def drop(d, x, y, s=1.0):
    c.poly(d, [(x, y - 40 * s), (x - 20 * s, y), (x + 20 * s, y)], (120, 170, 230), 4 * s)
    circ(d, x, y + 4 * s, 21 * s, fill=(120, 170, 230), w=4 * s)
    circ(d, x - 7 * s, y - 2 * s, 5 * s, fill=WHITE, outline=None, w=0)

def peephole(d, box, cx, cy, r):
    """Black out everything in the panel outside a circle: the view through the peephole."""
    x0, y0, x1, y1 = box
    top = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(180, 361, 6)]
    bot = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    c.poly(d, [(x0, cy), *top, (x1, cy), (x1, y0), (x0, y0)], (10, 10, 14), 0, None)
    c.poly(d, [(x1, cy), *bot, (x0, cy), (x0, y1), (x1, y1)], (10, 10, 14), 0, None)
    circ(d, cx, cy, r, fill=None, outline=(60, 60, 70), w=14)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: wet boot prints already running down her hallway floor; Mia frozen beside them
        far = hallway(d, ONE, 'basement')
        hall_trail(d, far, 1740, 9)
        c.cast(d, 'mia', 220, 1830, s=1.2, la=-150, ra=-20, look=1, lean=-6, face='scared', t=t, pj=True)
        if t > pp[1]: starburst(d, 820, 1180, min(1, pop(t, pp[1])) * 0.7, 'DING!')
    elif i == 1:
        # top: Mia leans to the peephole of her front door; bottom: the view through it, an empty snowy porch
        door(d, 120, 330, 470, 990, 'front')
        c.cast(d, 'mia', 700, 990, s=1.0, la=-20, ra=-110, look=-1, lean=-14, face=f, t=t, pj=True)
        peephole(d, BOT, 540, 1440, 360)
        if t > pp[1]: sign(d, 540, 1720, 'NOTHING', min(1, pop(t, pp[1])), 56, YEL, INK)
    elif i == 2:
        # close-up: a drop falls behind her and splashes; she turns her head
        y = 900 + min(1, max(0, (t - pp[0] + 0.6) / 0.6)) * 420
        if t < pp[0] + 0.1: drop(d, 840, y, 2.2)
        else:
            for a in range(0, 360, 45):
                circ(d, 840 + 110 * math.cos(math.radians(a)) * pop(t, pp[0]), 1330 + 40 * math.sin(math.radians(a)) * pop(t, pp[0]), 16, fill=(120, 170, 230), w=4)
            starburst(d, 830, 1100, min(1, pop(t, pp[0])) * 0.9, 'DRIP')
        c.cast(d, 'mia', 380, 1845, s=2.0, la=-20, ra=-20, look=1 if t > pp[1] else 0, face=f, t=t, pj=True)
    elif i == 3:
        # looking back at the front door: wet prints come from it, toward us; the bolt is still locked
        far = hallway(d, ONE, 'front')
        k = min(9, 1 + int(max(0, t - pp[0]) / 0.35)) if t > pp[0] else 0
        hall_trail(d, far, 1740, k, toward=True, last_pop=min(1, pop(t, pp[0] + (k - 1) * 0.35)))
        c.cast(d, 'mia', 870, 1830, s=1.2, la=-20, ra=-150, look=-1, lean=8, face=f, t=t, pj=True)
        if t > pp[1]: sign(d, 540, 640, 'STILL LOCKED', min(1, pop(t, pp[1])), 56, RED, WHITE)
    elif i == 4:
        # turning around: the prints go right past her, down the hall, to the basement door
        far = hallway(d, ONE, 'basement')
        k = min(9, 1 + int(max(0, t - pp[0]) / 0.3)) if t > pp[0] else 0
        hall_trail(d, far, 1740, k, last_pop=min(1, pop(t, pp[0] + (k - 1) * 0.3)))
        c.cast(d, 'mia', 200, 1830, s=1.2, la=-20, ra=-20, look=1, lean=-12, face=f, t=t, pj=True)
        if t > pp[1]: sign(d, 540, 640, 'BASEMENT', min(1, pop(t, pp[1])), 56, YEL, INK)
    else:
        # top: the basement door close up; its bolt, slid open; bottom: Mia, wide-eyed
        door(d, 300, 200, 780, 1000, 'basement', locked=False)
        if t > pp[1]:
            circ(d, 684, 536, 120 * min(1, pop(t, pp[1])), fill=None, outline=RED, w=12)  # ring the slid-back bolt
            starburst(d, 190, 560, min(1, pop(t, pp[1])) * 0.8, 'OPEN!')
        c.cast(d, 'mia', 540, 1845, s=1.6, la=-20, ra=-20, look=0, face='scared' if t > pp[1] else f, t=t, pj=True)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .1), (0, .9), (1, .9), (2, .9), (3, .9), (4, .3), (4, .95), (5, .5), (5, .98)])
