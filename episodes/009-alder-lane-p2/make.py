"""The Stop I Never Added, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ['THE DOOR OPENED', 'BEFORE I KNOCKED'], 'FOLLOW FOR PART 3', 960
SCENES = [
    [('dramatic', "So my used car's GPS had led me"), ('dramatic', 'to a house at the end of a dead end road.')],
    [('creeped out', 'An old man stepped onto the porch with a flashlight.'), ('creeped out', 'He pointed it right at my car.')],
    [('serious', '"You\'re not Ray."')],
    [('nervous', 'Ray, it turned out, was the last owner.')],
    [('dramatic whisper', 'The old man came closer and said,'), ('dramatic whisper', '"Ray came every night for six years.'),
     ('dramatic whisper', 'They\'re hungry."')],
    [('creeped out', 'Then he walked me behind the house,'), ('creeped out', 'into the dark trees'),
     ('creeped out', 'and switched off his flashlight.')],
    [('gasps', 'Two glowing eyes.'), ('gasps', 'Then six.'), ('gasps', 'Then twenty.'), ('gasps', 'And they were all coming toward me.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (6, 10, 36, 150)
MAP_BG, ROAD, ROUTE, ORANGE, WARM = (18, 30, 54), (52, 70, 104), (70, 170, 255), (255, 150, 40), (255, 214, 120)
HAIR, CAR, BEAM = (88, 52, 36), (190, 60, 60), (255, 246, 190)
DARK, DARK2, PINE = (8, 12, 20), (13, 19, 30), (14, 34, 28)
_scratch = ImageDraw.Draw(Image.new('RGBA', (1, 1)))  # dry run of a pose, to find a hand before drawing what goes behind it

def panels(i, t, T):
    if i == 0: return [(TOP, 'speed', (14, 18, 34), (22, 28, 48)), (BOT, 'neighbor_night', (560, 950), (6, 10, 36, 80), 1.1)]
    if i == 1: return [(TOP, 'his_door_night', (650, 760), (6, 10, 36, 40), 1.1), (BOT, 'speed', (14, 18, 34), (22, 28, 48))]
    if i == 2: return [(ONE, 'speed', (30, 20, 44), (44, 30, 60))]
    if i == 3: return [(TOP, 'speed', (14, 18, 34), (22, 28, 48)), (BOT, 'speed', (40, 26, 46), (56, 38, 64))]
    if i == 4: return [(ONE, 'neighbor_night', (540, 1300), (6, 10, 36, 90), 1.05)]
    return [(ONE, 'speed', DARK, DARK2)]

def pops(i, T):
    g = T['segs']
    return [lambda: [0.05, g[1]['words'][9][0]],
            lambda: [g[0]['words'][9][0], g[1]['words'][1][0]],
            lambda: [g[0]['words'][0][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][6][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][5][0], g[2]['t0']],
            lambda: [g[1]['t0'], g[2]['words'][1][0]],
            lambda: [g[0]['t0'], g[1]['words'][1][0], g[2]['words'][1][0], g[3]['t0']]][i]()

def sfx(i, T):
    g, pp = T['segs'], pops(i, T)
    if i == 0: return [(0.05, 'beep')]
    if i == 1: return [(pp[1], 'whoosh')]
    if i == 2: return [(pp[0], 'step')]
    if i == 4: return [(pp[2], 'step')]
    if i == 5: return [(pp[1], 'beep')]
    if i == 6: return [(pp[0], 'creak'), (pp[1], 'creak'), (pp[2], 'creak'), (pp[3], 'whoosh')]
    return []

# ---------- props ----------
def gps(d, x0, y0, x1, y1, t, banner=None, bcol=ORANGE, arrived=0.0):
    """The car's GPS screen: dark map, route ending at a red pin at the end of a dead-end road."""
    rrect(d, x0 - 24, y0 - 24, x1 + 24, y1 + 24, r=36, fill=(40, 42, 50), w=8)
    rrect(d, x0, y0, x1, y1, r=16, fill=MAP_BG, w=0, outline=None)
    w, h = x1 - x0, y1 - y0
    for k in range(1, 6): line(d, [(x0 + w * k / 6, y0 + 4), (x0 + w * k / 6 + 40, y1 - 4)], 12, ROAD)
    car_xy, pin_xy = (x0 + w * 0.5, y0 + h * 0.86), (x0 + w * 0.5, y0 + h * 0.42)
    line(d, [car_xy, pin_xy], 16, ROUTE)
    line(d, [(pin_xy[0] - 60, pin_xy[1] - 30), (pin_xy[0] + 60, pin_xy[1] - 30)], 14, (200, 70, 70))  # road ends here
    px, py = pin_xy
    c.poly(d, [(px - 30, py - 60), (px + 30, py - 60), (px, py)], RED, 6)
    circ(d, px, py - 66, 34, fill=RED, w=6); circ(d, px, py - 66, 12, fill=WHITE, outline=None, w=0)
    if arrived > 0:
        for j in range(2):
            r = (40 + 70 * ((t * 1.5 + j / 2) % 1)) * arrived
            circ(d, px, py, r, fill=None, outline=(255, 80, 80), w=5)
    cx, cy = car_xy[0], car_xy[1] - (car_xy[1] - py - 40) * arrived
    c.poly(d, [(cx, cy - 34), (cx + 24, cy + 24), (cx, cy + 12), (cx - 24, cy + 24)], WHITE, 5)
    if banner:
        flash = 1 if int(t * 4) % 2 == 0 else 0.85
        rrect(d, x0 + 20, y0 + 20, x1 - 20, y0 + 20 + 52 * len(banner) + 36, r=14, fill=tuple(int(v * flash) for v in bcol), w=6)
        for j, l in enumerate(banner): ctext(d, (x0 + x1) / 2, y0 + 64 + j * 52, l, 44, INK)

def mia_car(d, x, y, t, f, drive=True, glare=0.0):
    """Her used red car side-on (as in Part 1), Mia at the wheel; glare = the flashlight in her face."""
    b = math.sin(t * 30) * 3 if drive else 0
    rrect(d, x - 260, y - 150 + b, x + 260, y - 40 + b, r=40, fill=CAR, w=8)
    c.poly(d, [(x - 150, y - 146 + b), (x - 90, y - 250 + b), (x + 110, y - 250 + b), (x + 180, y - 146 + b)], CAR, 8)
    c.poly(d, [(x - 10, y - 152 + b), (x - 10, y - 232 + b), (x + 104, y - 232 + b), (x + 152, y - 152 + b)], (110, 140, 170), 6)
    hx, hy = x + 54, y - 196 + b
    c.poly(d, [(hx - 38, hy - 10), (hx - 44, hy + 44), (hx + 30, hy + 44), (hx + 36, hy - 10)], HAIR, 5)
    circ(d, hx, hy, 34, fill=WHITE, w=6)
    d.chord([P(hx - 36), P(hy - 38), P(hx + 36), P(hy + 6)], 180, 360, fill=HAIR, outline=INK, width=P(5))
    circ(d, hx - 22, hy - 22, 8, fill=(240, 90, 140), w=3)
    ex = hx + 8
    if glare > 0.3:  # squinting into the light
        for sx in (-12, 12): line(d, [(ex + sx - 7, hy + 4), (ex + sx + 7, hy + 8)], 4)
        circ(d, ex, hy + 22, 6, fill=(200, 60, 70), w=3)
    else:
        big = f in ('o', 'scared')
        for sx in (-12, 12): circ(d, ex + sx, hy + 6, 6 if big else 4, fill=INK, outline=None, w=0)
        if big: circ(d, ex, hy + 22, 7, fill=(200, 60, 70), w=3)
        else: line(d, [(ex - 8, hy + 22), (ex + 8, hy + 20)], 4)
    for wx in (x - 160, x + 160):
        circ(d, wx, y - 36 + b, 52, fill=(40, 40, 48), w=8); circ(d, wx, y - 36 + b, 20, fill=(190, 190, 200), w=5)
    circ(d, x + 250, y - 110 + b, 18, fill=(255, 240, 150), w=5)

def torch(d, hx, hy, ang, on=True):
    """Walt's flashlight in his hand at (hx, hy), pointing at angle ang (degrees, 0 = right)."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    tip = (hx + ux * 46, hy + uy * 46); tail = (hx - ux * 26, hy - uy * 26)
    line(d, [tail, tip], 30, INK); line(d, [tail, tip], 20, (90, 96, 110))
    circ(d, tip[0], tip[1], 17, fill=BEAM if on else (120, 120, 120), w=5)
    return tip

def beam(d, tip, ang, length, spread, alpha=110):
    """A soft cone of light from tip; drawn before the characters so it never covers a face."""
    for j, k in enumerate((1.0, 0.7, 0.4)):
        a0, a1 = math.radians(ang - spread * k), math.radians(ang + spread * k)
        pts = [tip, (tip[0] + math.cos(a0) * length, tip[1] + math.sin(a0) * length), (tip[0] + math.cos(a1) * length, tip[1] + math.sin(a1) * length)]
        c.poly(d, pts, BEAM + (int(alpha * (0.5 + 0.25 * j)),), 0, None)

def walt_with_torch(d, x, y, s, ang, length, spread, on=True, look=0, fc='flat', la=-18, lean=0, t=0, left=False):
    """Walt holding the flashlight out in his right hand; the beam goes behind him."""
    kw = dict(s=s, la=-80, ra=20 + la, look=look, face=fc, lean=lean, t=t) if left else dict(s=s, la=la, ra=60, look=look, face=fc, lean=lean, t=t)
    hand = c.cast(_scratch, 'walt', x, y, **kw)['lh' if left else 'rh']
    a = math.radians(ang); tip = (hand[0] + math.cos(a) * 46 * s, hand[1] + math.sin(a) * 46 * s)
    if on: beam(d, tip, ang, length, spread)
    c.cast(d, 'walt', x, y, **kw)
    torch(d, hand[0], hand[1], ang, on)

def tree(d, x, y, h, col=PINE):
    line(d, [(x, y), (x, y - h * 0.2)], 26, (40, 30, 26))
    for k in range(3):
        yy = y - h * (0.15 + 0.28 * k); ww = h * (0.34 - 0.08 * k)
        c.poly(d, [(x - ww, yy), (x, yy - h * 0.42), (x + ww, yy)], col, 6)

def eyes(d, x, y, k, t, seed):
    """One pair of glowing eyes in the dark (round pupils: nothing gives away what they are yet)."""
    if k <= 0.05: return
    blink = 0.15 if (t * 0.7 + seed * 0.37) % 3 < 0.08 else 1
    for sx in (-1, 1):
        ex = x + sx * 26 * k
        d.ellipse([P(ex - 30 * k), P(y - 30 * k * blink), P(ex + 30 * k), P(y + 30 * k * blink)], fill=(190, 255, 120, 60))
        d.ellipse([P(ex - 15 * k), P(y - 11 * k * blink), P(ex + 15 * k), P(y + 11 * k * blink)], fill=(214, 255, 120))
        circ(d, ex, y, 4.5 * k * blink, fill=INK, outline=None, w=0)

# 20 pairs: (x, y) in the trees; the first 2 eyes (1 pair), then 6 eyes (3 pairs), then 20 eyes (10 pairs)
EYES = [(700, 720), (520, 640), (880, 820), (640, 960), (450, 860), (960, 620), (780, 520), (590, 800), (900, 1040), (760, 1150)]

def clip_edges(d):
    """Trees and beams stop at the panel's side edges (paint the paper margin back)."""
    for x0, x1 in ((0, 26), (1054, 1080)): d.rectangle([P(x0), 0, P(x1), P(1920)], fill=c.PAPER)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # top: the GPS arrow reaches the pin, YOU HAVE ARRIVED; bottom: her car rolls up to the lone house
        arr = min(1, t / 1.6)
        gps(d, 140, 380, 940, 930, t, banner=['YOU HAVE ARRIVED', '14 ALDER LN'] if arr >= 1 else ['14 ALDER LN'], arrived=arr)
        x = 260 + 300 * min(1, t / 1.6) ** 0.5
        mia_car(d, x, 1760, t, f, drive=t < 1.6)
        if t > pp[1]: sign(d, 820, 1180, 'DEAD END', min(1, pop(t, pp[1])), 52, INK, YEL)
    elif i == 1:
        # top: Walt steps out of the open door with a flashlight; bottom: it swings onto her windshield
        x0, y0 = c.MAP[0](392, 100); x1, y1 = c.MAP[0](940, 1180)
        d.rectangle([P(x0), P(max(y0, 66)), P(x1), P(min(y1, 1000))], fill=WARM + (235,))
        step = min(1, pop(t, 0.0, 0.6))
        wx, wy = c.MAP[0](660, 1180)
        aim = t > pp[1]
        walt_with_torch(d, wx + 120 * (1 - step), min(wy, 975), 1.05, 150 if aim else 60, 150, 12, fc='flat', look=-1 if aim else 0, t=t)
        glare = min(1, pop(t, pp[1], 0.3)) if aim else 0
        if aim:
            c.poly(d, [(1060, 1100), (360, 1420), (520, 1720)], BEAM + (int(120 * glare),), 0, None)  # beam from the top right
        mia_car(d, 460, 1780, t, f, drive=False, glare=glare)
        if aim: starburst(d, 870, 1240, glare * 0.75, 'FLASH!')
    elif i == 2:
        # close-up: Walt, lit from below by his flashlight; the line pops
        k = min(1, pop(t, 0.0, 0.4))
        c.cast(d, 'walt', 540, 2140, s=2.5, la=-20, ra=20, face='flat', look=0, t=t)
        sign(d, 540, 520, "YOU'RE NOT RAY.", min(1, pop(t, pp[0])), 76, (20, 30, 60), (255, 236, 150))
    elif i == 3:
        # top: the GPS settings page shows DRIVER 1: RAY; bottom: Mia realising
        rrect(d, 116, 356, 964, 944, r=36, fill=(40, 42, 50), w=8)
        rrect(d, 140, 380, 940, 920, r=16, fill=(236, 240, 246), w=0, outline=None)
        rrect(d, 140, 380, 940, 470, r=16, fill=(30, 60, 110), w=0, outline=None)
        ctext(d, 540, 425, 'SAVED DRIVERS', 50, WHITE)
        k = min(1, pop(t, pp[0]))
        circ(d, 270, 560, 70 * k, fill=(170, 176, 190), w=6)  # blank avatar: Ray is never shown
        ctext(d, 270, 560, '?', 80 * k, WHITE)
        ctext(d, 380, 530, 'DRIVER 1: RAY', 54 * k, INK, anchor='lm')
        ctext(d, 380, 594, 'HOME: 14 ALDER LN', 40 * k, (90, 96, 110), anchor='lm')
        ctext(d, 270, 760, 'DRIVER 2:', 46, INK, anchor='lm'); rrect(d, 520, 725, 880, 800, r=10, fill=WHITE, outline=(190, 196, 206), w=4)
        if int(t * 2) % 2 == 0: line(d, [(540, 740), (540, 785)], 5)  # empty slot, cursor blinking: hers was never added
        c.cast(d, 'mia', 540, 2060, s=2.2, la=-30, ra=30, look=-1, face=f, t=t)
        if t > pp[1]: sign(d, 540, 1100, 'THE LAST OWNER', min(1, pop(t, pp[1])), 56, INK, YEL)
    elif i == 4:
        # on the lawn, Walt leans in close; the words pop
        lean = -26 * min(1, pop(t, pp[0], 0.5))
        walt_with_torch(d, 760, 1720, 1.45, 100, 260, 14, fc='flat', look=-1, lean=lean, t=t)
        c.cast(d, 'mia', 300, 1720, s=1.45, la=-160, ra=-20, look=1, lean=-10 if t > pp[2] else 0, face=f, t=t)
        if t > pp[1]: sign(d, 540, 560, 'EVERY NIGHT. 6 YEARS.', min(1, pop(t, pp[1])), 54, INK, YEL)
        if t > pp[2]: sign(d, 540, 800, "THEY'RE HUNGRY.", min(1, pop(t, pp[2])), 76, RED, WHITE)
    elif i == 5:
        # the dark trees behind the house; walking in, then CLICK: the flashlight goes off
        off = t > pp[1]
        for x, y, h in ((120, 1500, 900), (960, 1520, 1000), (420, 1180, 600), (760, 1150, 560), (590, 1060, 420)):
            tree(d, x, y, h)
        if off:  # the whole wood goes darker, behind the two of them
            k = min(1, (t - pp[1]) / 0.3)
            d.rectangle([P(26), P(60), P(1054), P(1860)], fill=(0, 0, 0, int(140 * k)))
        walk = math.sin(t * 9)
        walt_with_torch(d, 560 - 30 * t / T['dur'], 1720, 1.35, 172, 500, 14, on=not off, fc='flat', look=-1, la=14 * walk, t=t, left=True)
        c.cast(d, 'mia', 860 - 30 * t / T['dur'], 1720, s=1.35, la=-30 - 10 * walk, ra=30, ll=-6 + 8 * walk, rl=6 - 8 * walk, look=-1 if not off else 0,
               face=f, t=t)
        clip_edges(d)
        if off:
            starburst(d, 300, 1000, min(1, pop(t, pp[1])) * 0.8, 'CLICK')
    else:
        # pitch dark: eyes appear two, six, twenty, then all of them come closer; Mia frozen bottom left
        for x, y, h in ((140, 1300, 900), (990, 1260, 900)): tree(d, x, y, h, (10, 22, 20))
        n = 0 if t < pp[0] else 1 if t < pp[1] else 3 if t < pp[2] else 10
        come = max(0, (t - pp[3]) / max(0.5, T['segs'][-1]['t1'] - pp[3]))
        for j, (x, y) in enumerate(EYES[:n]):
            t_in = pp[0] if j < 1 else pp[1] if j < 3 else pp[2]
            k = min(1, pop(t, t_in + 0.05 * j)) * (1 + 0.5 * min(1, come))
            eyes(d, x + (x - 700) * 0.3 * min(1, come), y + 160 * min(1, come), k, t, j)
        c.cast(d, 'mia', 250, 1790, s=1.4, la=-150, ra=-150, look=1, face=f, t=t)
        clip_edges(d)
        if n == 10 and come < 0.05: ctext(d, 760, 1420, '20', 120 * min(1, pop(t, pp[2])), (214, 255, 120), stroke=4, sc=INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .3), (1, .9), (2, .7), (3, .8), (4, .5), (4, .95), (5, .4), (5, .95), (6, .6), (6, .85)])
