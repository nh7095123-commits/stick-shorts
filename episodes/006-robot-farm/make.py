"""Build to Survive: the Robot Farm (comic style, one long part, ~80 s). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 4.6  # tail: a beat on the family, then the question holds ~3 s
PART, HOOK, END_CARD, END_Y = 1, [], 'WOULD YOU LET IT IN?', 700  # no hook card: the first caption is the hook
END_DELAY, MAX_SECONDS = 1.5, 100  # TikTok wants this one over a minute
TAGS = ['RIGHT NOW'] * 2 + ['DAY 1'] * 3 + ['DAY 7'] * 4 + ['DAY 15'] * 2 + ['DAY 40'] * 3 + ['DAY 100'] * 5
SCENES = [
    [('scared', 'The robots are hunting us.')],
    [('determined', "So you run to Grandpa Walt's farm."), ('determined', 'No tech for miles.')],
    [('worried', 'Then your phone lights up.'), ('scared', 'Somewhere out there, a drone heard it.')],
    [('scared', 'A searchlight swings toward the farm.')],
    [('determined', 'Marcus grabs the phone and drops it down the well.'), ('determined', 'Everything that beeps goes in after it.')],
    [('determined', 'Next, Marcus digs a trench around the whole farm and floods it.')],
    [('dramatic', 'Then a robot rolls up to the edge.')],
    [('smug', 'Its wheels spin.'), ('smug', 'And spin.'), ('smug', "It's stuck.")],
    [('worried', 'But the drones just fly right over the mud.'), ('worried', 'You need somewhere to hide.')],
    [('warm', 'Walt hooks the old windmill to a pump, and the corn shoots up.')],
    [('warm', 'Tall enough to vanish in.')],
    [('scared', 'Then one night, a drone comes back.'), ('scared', 'Its spotlight slides across the corn, right toward you.')],
    [('dramatic', 'It stops on a scarecrow wrapped in tinfoil.'), ('smug', 'It thinks it found a person.')],
    [('warm', 'It scans it, and flies away.')],
    [('smug', 'Now the farm is a fortress.')],
    [('dramatic', 'Then one morning, something beeps at the gate.')],
    [('scared', 'Nobody moves.')],
    [('dramatic', "It's a robot."), ('dramatic', 'No weapons.'), ('dramatic', 'Just a shovel.')],
    [('shocked', 'It beeps, "Can I farm with you?"')],
]
ONE = (26, 60, 1054, 1860)
GRASS, DIRT, MUD, WOOD, HAY = (120, 180, 90), (150, 110, 70), (110, 76, 50), (150, 104, 70), (236, 196, 90)
SKY = {'dusk': ((70, 50, 110), (250, 140, 90)), 'day': ((120, 190, 240), (200, 230, 250)), 'night': ((14, 18, 44), (40, 44, 90))}

def panels(i, t, T):
    return [(ONE, 'speed', (0, 0, 0), (0, 0, 0))]  # every set is drawn in scene()

def w(T, seg, k):
    return T['segs'][seg]['words'][k][0]

def pops(i, T):
    g = T['segs']
    return {0: lambda: [w(T, 0, 1)], 1: lambda: [w(T, 0, 6)], 2: lambda: [w(T, 0, 3), w(T, 1, 4)], 3: lambda: [w(T, 0, 1)],
            4: lambda: [w(T, 0, 9)], 6: lambda: [w(T, 0, 2)], 7: lambda: [g[2]['t0']], 11: lambda: [g[1]['t0']],
            12: lambda: [w(T, 0, 4), w(T, 1, 5)], 15: lambda: [w(T, 0, 4)], 17: lambda: [w(T, 0, 2), w(T, 2, 2)]}.get(i, list)()

def sfx(i, T):
    """Each key action gets its own sound."""
    g = T['segs']
    return {2: lambda: [(w(T, 0, 3), 'beep'), (w(T, 0, 3) + 0.5, 'beep')], 4: lambda: [(w(T, 0, 6), 'beep'), (w(T, 0, 9), 'splash')],
            5: lambda: [(w(T, 0, 10), 'splash')], 7: lambda: [(0.1, 'whirr'), (g[1]['t0'], 'whirr')], 8: lambda: [(w(T, 0, 3), 'whoosh')],
            10: lambda: [(0.4, 'whoosh')], 11: lambda: [(0.2, 'whirr')], 13: lambda: [(w(T, 0, 4), 'whoosh')],
            15: lambda: [(w(T, 0, 4), 'beep')], 18: lambda: [(w(T, 0, 1), 'beep')]}.get(i, list)()

# ---------- sets ----------
def sky(d, kind, horizon):
    top, bot = SKY[kind]
    n = 14
    for j in range(n):
        u = j / (n - 1); col = tuple(int(a + (b - a) * u) for a, b in zip(top, bot))
        y0 = 60 + (horizon - 60) * j / n
        d.rectangle([P(26), P(y0), P(1054), P(y0 + (horizon - 60) / n + 2)], fill=col)
    if kind == 'day':  # sun and two clouds fill the big sky
        circ(d, 880, 460, 70, fill=(255, 220, 90), w=6)
        for cx, cy in ((260, 560), (640, 420)):
            for dx, r in ((-60, 44), (0, 62), (60, 44)): circ(d, cx + dx, cy, r, fill=WHITE, outline=None, w=0)

def ground(d, y, col=GRASS):
    d.rectangle([P(26), P(y), P(1054), P(1860)], fill=col)
    d.chord([P(-300), P(y - 90), P(700), P(y + 160)], 180, 360, fill=tuple(max(0, v - 18) for v in col))  # a rolling hill
    line(d, [(26, y), (1054, y)], 0)

def farmhouse(d, x, y, s=1.0, lit=False):
    w, h = 220 * s, 250 * s
    rrect(d, x - w, y - h, x + w, y, r=4, fill=(238, 230, 214), w=8 * s)
    for j in range(1, 6): line(d, [(x - w, y - h + j * h / 6), (x + w, y - h + j * h / 6)], 3 * s, (200, 190, 170))
    c.poly(d, [(x - w - 30 * s, y - h), (x, y - h - 170 * s), (x + w + 30 * s, y - h)], (170, 60, 50), 8 * s)
    win = (255, 210, 120) if lit else (150, 200, 230)
    for wx in (-120, 120):
        rrect(d, x + wx * s - 46 * s, y - h + 50 * s, x + wx * s + 46 * s, y - h + 140 * s, r=4, fill=win, w=6 * s)
        line(d, [(x + wx * s, y - h + 50 * s), (x + wx * s, y - h + 140 * s)], 4 * s)
    rrect(d, x - 40 * s, y - 130 * s, x + 40 * s, y, r=4, fill=WOOD, w=6 * s)
    rrect(d, x - w - 20 * s, y - 16 * s, x + w + 20 * s, y + 8 * s, r=3, fill=WOOD, w=5 * s)  # porch boards

def well(d, x, y, s=1.0):
    for px in (-110, 110): rrect(d, x + px * s - 10 * s, y - 330 * s, x + px * s + 10 * s, y - 60 * s, r=3, fill=WOOD, w=5 * s)
    c.poly(d, [(x - 150 * s, y - 320 * s), (x, y - 400 * s), (x + 150 * s, y - 320 * s)], (170, 60, 50), 6 * s)
    line(d, [(x - 110 * s, y - 280 * s), (x + 110 * s, y - 280 * s)], 10 * s, WOOD)
    line(d, [(x, y - 280 * s), (x, y - 170 * s)], 4 * s)
    rrect(d, x - 22 * s, y - 180 * s, x + 22 * s, y - 140 * s, r=4, fill=(120, 120, 130), w=4 * s)  # the bucket
    rrect(d, x - 130 * s, y - 90 * s, x + 130 * s, y + 30 * s, r=10, fill=(160, 160, 166), w=8 * s)
    d.ellipse([P(x - 130 * s), P(y - 120 * s), P(x + 130 * s), P(y - 60 * s)], fill=(30, 30, 40), outline=INK, width=P(8 * s))
    for j in range(5): line(d, [(x - 130 * s + j * 65 * s, y - 70 * s), (x - 130 * s + j * 65 * s, y + 30 * s)], 4 * s, (120, 120, 130))

def gadget(d, x, y, kind, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)
    if kind == 0:  # phone
        c.poly(d, [R(-22, -40), R(22, -40), R(22, 40), R(-22, 40)], (40, 40, 48), 5)
        c.poly(d, [R(-15, -30), R(15, -30), R(15, 28), R(-15, 28)], (110, 180, 240), 0, None)
    elif kind == 1:  # smart speaker
        c.poly(d, [R(-26, -36), R(26, -36), R(26, 36), R(-26, 36)], (70, 70, 80), 5)
        circ(d, *R(0, -24), 8, fill=(80, 200, 255), w=3)
    else:  # tablet
        c.poly(d, [R(-50, -36), R(50, -36), R(50, 36), R(-50, 36)], (40, 40, 48), 5)
        c.poly(d, [R(-40, -27), R(40, -27), R(40, 27), R(-40, 27)], (150, 120, 230), 0, None)

def robot(d, x, y, s=1.0, t=0, eye=(255, 60, 60), shake=0, walk=0.0, wheels=False):
    """One of the robots: white shell, dark visor, glowing eyes, a blinking antenna. y = feet."""
    x += math.sin(t * 50) * shake
    sw = math.sin(t * 9) * 14 * walk
    if wheels:  # two spinning wheels instead of legs
        for sx in (-60, 60):
            circ(d, x + sx * s, y - 60 * s, 60 * s, fill=(40, 40, 48), w=6 * s)
            for k in range(3):
                a = t * 14 + k * 2.1
                line(d, [(x + sx * s, y - 60 * s), (x + sx * s + 44 * s * math.cos(a), y - 60 * s + 44 * s * math.sin(a))], 6 * s, (150, 150, 160))
    else:
        for sx, a in ((-26, sw), (26, -sw)):
            line(d, [(x + sx * s, y - 120 * s), (x + sx * s + a * s, y - 8 * s)], 26 * s, INK); line(d, [(x + sx * s, y - 120 * s), (x + sx * s + a * s, y - 8 * s)], 14 * s, (220, 224, 232))
    rrect(d, x - 70 * s, y - 280 * s, x + 70 * s, y - 110 * s, r=30 * s, fill=(240, 242, 246), w=8 * s)
    circ(d, x, y - 200 * s, 18 * s, fill=eye, w=5 * s)  # chest light
    rrect(d, x - 60 * s, y - 400 * s, x + 60 * s, y - 290 * s, r=34 * s, fill=(240, 242, 246), w=8 * s)
    rrect(d, x - 46 * s, y - 372 * s, x + 46 * s, y - 320 * s, r=22 * s, fill=(30, 34, 46), w=0, outline=None)
    for ex in (-20, 20): circ(d, x + ex * s, y - 346 * s, 10 * s, fill=eye, w=0, outline=None)
    line(d, [(x, y - 400 * s), (x, y - 440 * s)], 6 * s)
    circ(d, x, y - 446 * s, 10 * s, fill=eye if int(t * 3) % 2 else (240, 242, 246), w=4 * s)
    return dict(lh=(x - 80 * s, y - 230 * s), rh=(x + 80 * s, y - 230 * s), head=(x, y - 345 * s))

def drone(d, x, y, s=1.0, t=0, beam=None):
    if beam:  # a red scanning cone down to the ground point, drawn behind the drone
        bx, by = beam
        c.poly(d, [(x - 14 * s, y + 20 * s), (x + 14 * s, y + 20 * s), (bx + 90, by), (bx - 90, by)], (255, 214, 205), 0, None)
    for sx in (-1, 1):
        line(d, [(x, y), (x + sx * 70 * s, y - 16 * s)], 10 * s)
        w = 46 * s * abs(math.sin(t * 40 + sx))  # spinning rotors
        d.ellipse([P(x + sx * 70 * s - w), P(y - 26 * s), P(x + sx * 70 * s + w), P(y - 10 * s)], fill=(200, 204, 214), outline=INK, width=P(3 * s))
    d.ellipse([P(x - 46 * s), P(y - 24 * s), P(x + 46 * s), P(y + 24 * s)], fill=(240, 242, 246), outline=INK, width=P(6 * s))
    circ(d, x, y + 8 * s, 12 * s, fill=(255, 60, 60), w=4 * s)

def windmill(d, x, y, s=1.0, t=0):
    top = y - 640 * s
    for sx in (-1, 1): line(d, [(x + sx * 110 * s, y), (x + sx * 24 * s, top)], 12 * s, WOOD)
    for j in range(1, 6):
        yy = y - j * 110 * s; hw = 110 * s - (110 - 24) * s * j * 110 / 640
        line(d, [(x - hw, yy), (x + hw, yy)], 8 * s, WOOD)
    ang = t * 1.6
    for k in range(6):
        a = ang + k * math.pi / 3
        ex, ey = x + 230 * s * math.cos(a), top + 230 * s * math.sin(a)
        nx, ny = -math.sin(a) * 30 * s, math.cos(a) * 30 * s
        c.poly(d, [(x + (ex - x) * 0.25, top + (ey - top) * 0.25), (ex, ey), (ex + nx, ey + ny), (x + (ex - x) * 0.25 + nx, top + (ey - top) * 0.25 + ny)], (236, 230, 214), 5 * s)
    circ(d, x, top, 22 * s, fill=(170, 60, 50), w=6 * s)
    c.poly(d, [(x + 20 * s, top - 14 * s), (x + 170 * s, top - 60 * s), (x + 170 * s, top + 30 * s), (x + 20 * s, top + 14 * s)], (170, 60, 50), 5 * s)  # tail vane

def pump(d, x, y, t, k=1.0):
    rrect(d, x - 26, y - 230, x + 26, y, r=8, fill=(60, 150, 90), w=7)
    line(d, [(x, y - 220), (x - 110, y - 260 + 20 * math.sin(t * 6))], 12)
    line(d, [(x + 26, y - 150), (x + 80, y - 150)], 16); line(d, [(x + 26, y - 150), (x + 80, y - 150)], 8, (60, 150, 90))
    if k > 0.05:  # the water
        line(d, [(x + 80, y - 140), (x + 84, y - 50)], 16 * k, (120, 190, 250))
    rrect(d, x + 20, y - 60, x + 220, y + 10, r=6, fill=(160, 160, 166), w=7)
    rrect(d, x + 30, y - 52, x + 210, y - 30, r=4, fill=(120, 190, 250), w=0, outline=None)

def corn(d, x, y, h, t):
    if h < 20: return
    sway = math.sin(t * 2 + x) * 6
    line(d, [(x, y), (x + sway, y - h)], 10, (60, 120, 50))
    for j in range(3):  # long drooping leaves
        yy = y - h * (0.3 + j * 0.22); sx = 1 if j % 2 else -1
        c.poly(d, [(x, yy), (x + sx * 40, yy - 34), (x + sx * 80, yy - 10), (x + sx * 36, yy - 14)], (90, 170, 70), 4)
    if h > 200: d.ellipse([P(x + sway - 12), P(y - h * 0.62 - 40), P(x + sway + 14), P(y - h * 0.62 + 10)], fill=YEL, outline=INK, width=P(4))

def scarecrow(d, x, y, s=1.0, t=0, hit=0.0):
    line(d, [(x, y), (x, y - 360 * s)], 12 * s, WOOD)
    line(d, [(x - 140 * s, y - 280 * s), (x + 140 * s, y - 280 * s)], 12 * s, WOOD)
    silver = (205, 212, 222) if not hit else (232, 200, 206)
    c.poly(d, [(x - 130 * s, y - 296 * s), (x + 130 * s, y - 296 * s), (x + 70 * s, y - 130 * s), (x - 70 * s, y - 130 * s)], silver, 6 * s)
    for j in range(3): line(d, [(x - 60 * s + j * 50 * s, y - 280 * s), (x - 40 * s + j * 50 * s, y - 150 * s)], 4 * s, WHITE)  # foil shine
    circ(d, x, y - 340 * s, 46 * s, fill=silver, w=6 * s)
    d.ellipse([P(x - 100 * s), P(y - 380 * s), P(x + 100 * s), P(y - 350 * s)], fill=HAY, outline=INK, width=P(5 * s))
    d.chord([P(x - 50 * s), P(y - 430 * s), P(x + 50 * s), P(y - 350 * s)], 180, 360, fill=HAY, outline=INK, width=P(5 * s))

def hay_wall(d, x0, x1, y, rows=3):
    for r in range(rows):
        off = 60 if r % 2 else 0
        for bx in range(int(x0) - off, int(x1), 130):
            rrect(d, max(x0, bx), y - (r + 1) * 90, min(x1, bx + 126), y - r * 90, r=12, fill=HAY, w=6)
            for j in range(3): line(d, [(max(x0, bx) + 14, y - r * 90 - 24 - j * 22), (min(x1, bx + 126) - 14, y - r * 90 - 24 - j * 22)], 3, (200, 160, 60))

def gate(d, x0, x1, y0, y1):
    for bx in range(int(x0), int(x1) - 30, 70): rrect(d, bx, y0 + (10 if (bx // 70) % 2 else 0), min(x1, bx + 66), y1, r=4, fill=WOOD, w=6)
    line(d, [(x0, y0 + 60), (x1, y0 + 60)], 16, (120, 80, 52)); line(d, [(x0, y1 - 60), (x1, y1 - 60)], 16, (120, 80, 52))
    line(d, [(x0 + 10, y1 - 60), (x1 - 10, y0 + 60)], 14, (120, 80, 52))

def seedling(d, x, y):
    c.poly(d, [(x - 30, y - 50), (x + 30, y - 50), (x + 22, y), (x - 22, y)], (190, 100, 60), 5)
    line(d, [(x, y - 50), (x, y - 100)], 6, (60, 140, 60))
    for sx in (-1, 1): d.chord([P(x + (0 if sx > 0 else -40)), P(y - 120), P(x + (40 if sx > 0 else 0)), P(y - 80)], 0, 360, fill=(90, 180, 80), outline=INK, width=P(3))

def run(u, k):
    """Leg swing for running characters."""
    return math.sin(u * 12) * 22 * k


def phone(d, x, y, t, on=True, s=1.0):
    """Her phone, lit up and buzzing."""
    x += math.sin(t * 60) * 4 * on
    if on:
        for r in (70, 110):
            k = (t * 2 + r / 110) % 1
            d.ellipse([P(x - r * k * s), P(y - r * k * s), P(x + r * k * s), P(y + r * k * s)], outline=(120, 200, 255), width=P(5))
    rrect(d, x - 30 * s, y - 54 * s, x + 30 * s, y + 54 * s, r=10 * s, fill=(40, 40, 48), w=6 * s)
    rrect(d, x - 22 * s, y - 42 * s, x + 22 * s, y + 40 * s, r=4 * s, fill=(130, 210, 255) if on else (30, 34, 46), w=0, outline=None)

def overhead(d, t, dig=1.0, water=1.0, drone_u=None):
    """Bird's-eye view of the farm: the house, the field and the moat ring around it."""
    d.rectangle([P(26), P(60), P(1054), P(1860)], fill=GRASS)
    for r in range(6): line(d, [(120, 1200 + r * 90), (960, 1200 + r * 90)], 8, (100, 160, 70))  # crop rows
    cx, cy, rx, ry = 540, 1000, 400, 560
    n = max(2, int(72 * dig))
    pts = [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * k / 72), cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * k / 72)) for k in range(n)]
    line(d, pts, 70, MUD)
    if water > 0: line(d, pts[:max(2, int(len(pts) * water))], 34, (120, 190, 250))
    rrect(d, 400, 820, 680, 1060, r=6, fill=(170, 60, 50), w=8)  # the farmhouse roof
    line(d, [(400, 940), (680, 940)], 6)
    circ(d, 760, 1140, 40, fill=(160, 160, 166), w=6)  # the well
    if drone_u is not None:
        dx, dy = 140 + 800 * drone_u, 1700 - 1300 * drone_u
        d.ellipse([P(dx - 50), P(dy + 70), P(dx + 50), P(dy + 100)], fill=(70, 120, 60))  # its shadow
        drone(d, dx, dy, 1.0, t)

def fortress(d, t):
    """The farm on Day 100: moat, hay wall, windmill, corn, scarecrows."""
    sky(d, 'day', 1050); ground(d, 1050)
    farmhouse(d, 540, 1200, 0.7)
    windmill(d, 880, 1250, 0.55, t)
    for cx in range(80, 320, 60): corn(d, cx, 1260, 220, t + cx)
    scarecrow(d, 230, 1290, 0.5, t)
    hay_wall(d, 26, 1054, 1520, rows=2)
    gate(d, 420, 660, 1360, 1520)
    c.poly(d, [(26, 1540), (1054, 1540), (1054, 1640), (26, 1640)], MUD, 6)  # the moat
    line(d, [(60, 1590), (1020, 1590)], 14, (120, 190, 250))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    end = T['dur']
    if i == 0:
        # a hunting drone sweeps its scanner over the street
        sky(d, 'dusk', 1300); ground(d, 1300, (110, 110, 120))
        for hx, hw, hh in ((60, 180, 160), (330, 200, 210), (640, 170, 170)):
            c.poly(d, [(hx, 1300), (hx, 1300 - hh), (hx + hw / 2, 1300 - hh - 80), (hx + hw, 1300 - hh), (hx + hw, 1300)], (60, 44, 80), 0, None)
        drone(d, 540 + 40 * math.sin(t * 2), 800 + 20 * math.sin(t * 3), 3.0, t, beam=(540 + 300 * math.sin(t * 1.6), 1700))
        robot(d, 200, 1640, 0.8, t, walk=1); robot(d, 820, 1600, 0.7, t + 0.3, walk=1)
        starburst(d, 830, 560, min(1, pop(t, pp[0])) * 0.6, 'BZZT!')
    elif i == 1:
        # they sprint up the road to Walt's farm
        sky(d, 'dusk', 1060)
        d.chord([P(200), P(820), P(1300), P(1300)], 180, 360, fill=(70, 110, 70))
        farmhouse(d, 760, 1060, 0.55); windmill(d, 960, 1080, 0.35, t)
        ground(d, 1060, (110, 110, 120))
        c.poly(d, [(26, 1860), (600, 1060), (720, 1060), (1054, 1860)], (80, 82, 92), 0, None)
        go = min(1, t / end)
        c.cast(d, 'walt', 480 + 40 * go, 1560, s=0.85, la=-70, ra=60, ll=-6 + run(t, 1), rl=6 - run(t, 1), lean=12, look=1, face='scared', t=t)
        c.cast(d, 'marcus', 820 + 40 * go, 1660, s=1.0, la=-70, ra=60, ll=-6 + run(t + .5, 1), rl=6 - run(t + .5, 1), lean=12, look=1, face='annoyed', t=t)
        c.cast(d, 'priya', 230 + 40 * go, 1760, s=1.05, la=-70, ra=60, ll=-6 + run(t + 1, 1), rl=6 - run(t + 1, 1), lean=12, look=1, face=f, t=t)
        sign(d, 760, 640, "WALT'S FARM", min(1, pop(t, pp[0])), 52, YEL, INK)
    elif i == 2:
        # her phone lights up and buzzes in her hand; Marcus stares at it
        sky(d, 'dusk', 1200); ground(d, 1200, (90, 130, 80))
        farmhouse(d, 760, 1250, 0.8)
        on = t > pp[0]
        p = c.cast(d, 'priya', 300, 1800, s=1.25, la=-20, ra=40, look=1, face=f, t=t)  # phone held out at waist height, clear of her face
        phone(d, p['rh'][0] + 60, p['rh'][1] - 30, t, on, 1.3)
        c.cast(d, 'marcus', 800, 1760, s=1.05, la=-20, ra=-20, look=-1, face='o' if on else 'flat', t=t)
        if on: starburst(d, 330, 760, min(1, pop(t, pp[0])) * 0.6, 'BZZ BZZ')
        if t > pp[1]: drone(d, 900 + 30 * math.sin(t * 2), 520, 0.7, t)  # far off, it turns toward the sound
    elif i == 3:
        # wide: the drone's searchlight swings across the fields toward the farmhouse
        sky(d, 'dusk', 1150); ground(d, 1150, (80, 120, 70))
        farmhouse(d, 700, 1400, 0.9); well(d, 340, 1560, 0.7)
        u = min(1, t / end)
        drone(d, 180 + 120 * u, 560, 1.2, t, beam=(160 + 520 * u, 1500))
        farmhouse(d, 700, 1400, 0.9)  # the house stays in front of the beam
    elif i == 4:
        # close: Marcus snatches the buzzing phone and drops it down the well, SPLASH; then everything else follows
        sky(d, 'dusk', 1050); ground(d, 1050, (90, 130, 80))
        well(d, 640, 1760, 1.7)
        land = pp[0]
        mp = c.cast(d, 'marcus', 190, 1800, s=1.05, la=-20, ra=-150 if t < land - 0.6 else -60, look=1, face='big', t=t)
        u = min(1, max(0, (t - (land - 0.9)) / 0.9))
        sx, sy = mp['rh']
        if u < 1: phone(d, sx + (640 - sx) * u, sy - 40 + (1560 - sy) * u - 380 * math.sin(u * math.pi), t, True, 0.9)
        if t > land:
            k = min(1, pop(t, land))
            for j in range(7):
                a = math.pi * (0.15 + 0.7 * j / 6); r = 260 * k
                circ(d, 640 - r * math.cos(a), 1560 - r * math.sin(a), 14, fill=(120, 190, 250), w=4)
            if t < g[1]['t0']: starburst(d, 640, 1180, k * 0.8, 'SPLASH!')
        if t > g[1]['t0']:  # then every other gadget goes in after it
            for j in range(3):
                v = ((t - g[1]['t0'] - 0.3 * j) % 1.1) / 1.1
                if t - g[1]['t0'] < 0.3 * j: continue
                gadget(d, sx + (640 - sx) * v, sy + (1530 - sy) * v - 300 * math.sin(v * math.pi), j, v * 6)
    elif i == 5:
        # overhead: the trench rings the farm, then fills with water
        dig = min(1, t / (end * 0.65))
        water = min(1, max(0, (t - end * 0.65) / (end * 0.3)))
        overhead(d, t, dig, water)
        a = -math.pi / 2 + 2 * math.pi * dig
        c.cast(d, 'marcus', 540 + 400 * math.cos(a), 1000 + 560 * math.sin(a) + 120, s=0.45, la=-60, ra=60, look=1, face='annoyed', t=t)
    elif i == 6:
        # side view: a robot rolls up to the edge of the moat
        sky(d, 'day', 1100); ground(d, 1100)
        farmhouse(d, 220, 1150, 0.5)
        c.poly(d, [(26, 1500), (560, 1480), (560, 1860), (26, 1860)], MUD, 6)
        line(d, [(40, 1540), (540, 1525)], 16, (120, 190, 250))
        u = min(1, t / (end * 0.8))
        robot(d, 1000 - 380 * u, 1700, 1.0, t, wheels=True)
        if t > pp[0]: sign(d, 760, 900, 'ROLL... ROLL...', min(1, pop(t, pp[0])), 44, WHITE, INK)
    elif i == 7:
        # close-up: its wheels spin in the mud; it's stuck
        sky(d, 'day', 1000); ground(d, 1000)
        farmhouse(d, 860, 1040, 0.45)
        c.poly(d, [(26, 1300), (1054, 1260), (1054, 1860), (26, 1860)], MUD, 8)
        robot(d, 640, 1560, 1.5, t, shake=5, wheels=True)
        for j in range(6):
            v = ((t * 3 + j / 6) % 1)
            circ(d, 640 + (-1) ** j * (120 + 260 * v), 1560 - 300 * v + 380 * v * v, 16 * (1 - v) + 4, fill=MUD, w=3)
        c.poly(d, [(26, 1560), (1054, 1520), (1054, 1860), (26, 1860)], MUD, 0, None)
        c.cast(d, 'marcus', 160, 1700, s=1.0, la=-20, ra=-150, look=1, face='smug', t=t)
        if t > pp[0]: starburst(d, 840, 880, min(1, pop(t, pp[0])) * 0.7, 'STUCK!')
    elif i == 8:
        # overhead: a drone glides straight over the moat toward the house
        overhead(d, t, 1, 1, drone_u=min(1, t / end))
    elif i == 9:
        # the windmill turns, the pump waters the crop, and the corn shoots up
        sky(d, 'day', 1150); ground(d, 1150)
        windmill(d, 230, 1480, 0.9, t)
        pump(d, 420, 1600, t, 1)
        c.cast(d, 'walt', 300, 1820, s=0.95, la=-150, ra=20, look=1, face='smile', t=t)
        grow = min(1, max(0, (t - g[0]['words'][9][0]) / 1.2))
        for cx in range(680, 1040, 80): corn(d, cx, 1700, 140 + 560 * grow, t + cx)
        for k in range(6): line(d, [(640, 1560 + k * 20), (1040, 1560 + k * 20)], 4, (120, 190, 250)) if t > 0.6 and k % 2 == 0 else None  # irrigation
    elif i == 10:
        # she steps into the corn and vanishes
        sky(d, 'day', 1150); ground(d, 1150)
        go = min(1, t / (end * 0.7))
        if go < 0.75: c.cast(d, 'priya', 300 + 300 * go, 1780, s=1.1, la=-20, ra=60, look=1, face='smug', t=t)  # gone once she's in
        for cx in range(500, 1054, 70): corn(d, cx, 1860, 760, t + cx)
        for cx in range(530, 1054, 70): corn(d, cx, 1860, 700, t + cx + 1)  # a dense second row hides her once she's in
        if go == 1: starburst(d, 300, 900, min(1, pop(t, end * 0.7)) * 0.6, 'GONE!')
    elif i == 11:
        # night: the drone's spotlight slides across the corn toward her
        sky(d, 'night', 1250); circ(d, 880, 420, 60, fill=(250, 246, 220), w=6)
        ground(d, 1250, (40, 70, 50))
        for cx in range(60, 1054, 90): corn(d, cx, 1330, 220, t)
        u = min(1, max(0, (t - g[1]['t0']) / (end - g[1]['t0'])))
        bx = 920 - 600 * u
        drone(d, bx + 30, 620 + 10 * math.sin(t * 3), 1.3, t, beam=(bx, 1500))
        scarecrow(d, 560, 1640, 1.0, t)
        c.cast(d, 'priya', 190, 1830, s=1.05, la=-150, ra=-20, look=1, face='scared', t=t)
        for cx in (60, 150, 260, 350): corn(d, cx, 1860, 260, t + cx)
    elif i == 12:
        # the light stops on the tinfoil scarecrow; the drone thinks it's a person
        sky(d, 'night', 1250); circ(d, 880, 420, 60, fill=(250, 246, 220), w=6)
        ground(d, 1250, (40, 70, 50))
        for cx in range(60, 1054, 90): corn(d, cx, 1330, 220, t)
        u = min(1, t / 0.8)
        bx = 320 + 240 * u
        drone(d, bx, 620 + 10 * math.sin(t * 3), 1.3, t, beam=(bx, 1500))
        scarecrow(d, 560, 1640, 1.0, t, hit=1 if u == 1 else 0)
        c.cast(d, 'priya', 190, 1830, s=1.05, la=-150, ra=-20, look=1, face='o', t=t)
        for cx in (60, 150, 260, 350): corn(d, cx, 1860, 260, t + cx)
        if t > pp[1]: sign(d, 760, 900, 'HUMAN FOUND?', min(1, pop(t, pp[1])), 44, RED, WHITE)
    elif i == 13:
        # the drone flies off; hold on her relieved grin
        sky(d, 'night', 1250); ground(d, 1250, (40, 70, 50))
        for cx in range(60, 1054, 90): corn(d, cx, 1330, 220, t)
        u = min(1, max(0, (t - 0.6) / 1.4))
        drone(d, 560 + 340 * u, 620 - 300 * u, 1.3 - 1.0 * u, t)
        c.cast(d, 'priya', 540, 1830, s=1.5, la=-20, ra=-20, look=1, face='smug' if u > 0.5 else 'scared', t=t)
        for cx in range(60, 1054, 80): corn(d, cx, 1860, 300, t + cx)
    elif i == 14:
        # back to the wide shot: the farm is a fortress now
        fortress(d, t)
    elif i == 15:
        # on the porch they hear a beep at the gate (off to the right)
        sky(d, 'day', 1100); ground(d, 1100)
        farmhouse(d, 360, 1300, 1.0)
        for name, x in (('priya', 180), ('marcus', 380), ('walt', 580)):
            c.cast(d, name, x, 1760, s=1.0, la=-20, ra=-20, look=1, face='o' if t > pp[0] else 'smile', t=t)
        if t > pp[0]: starburst(d, 900, 1100, min(1, pop(t, pp[0])) * 0.8, 'BEEP')
    elif i == 16:
        # nobody moves: three frozen faces, sweat drops
        sky(d, 'day', 1100); ground(d, 1100)
        for name, x in (('priya', 220), ('marcus', 540), ('walt', 860)):
            c.cast(d, name, x, 1830, s=1.5, la=-20, ra=-20, look=1, face='o', t=t)
            circ(d, x + 110, 1160 + 30 * ((t * 1.5 + x) % 1), 14, fill=(150, 210, 250), w=4)
    elif i == 17:
        # the reveal at the gate: a robot, empty hands except for a shovel
        sky(d, 'day', 1150); ground(d, 1150)
        hay_wall(d, 26, 1054, 1420)
        gate(d, 380, 700, 1150, 1420)
        r = robot(d, 620, 1800, 1.3, t, eye=(90, 190, 255))
        line(d, [(r['rh'][0] + 20, r['rh'][1] - 160), (r['rh'][0] + 20, r['rh'][1] + 250)], 14, WOOD)
        c.poly(d, [(r['rh'][0] - 16, r['rh'][1] + 240), (r['rh'][0] + 56, r['rh'][1] + 240), (r['rh'][0] + 44, r['rh'][1] + 320), (r['rh'][0] - 4, r['rh'][1] + 320)], (150, 150, 160), 5)
        seedling(d, r['lh'][0] - 10, r['lh'][1] + 10)
        if t > pp[1]: sign(d, 880, 1000, 'A SHOVEL?', min(1, pop(t, pp[1])), 46, YEL, INK)
    else:
        # punch in on the robot for its line, then cut to the family's stunned faces before the question
        if t < g[0]['t1'] + 0.25:
            sky(d, 'day', 1150); ground(d, 1150); hay_wall(d, 26, 1054, 1300)
            r = robot(d, 540, 1850, 2.0, t, eye=(90, 190, 255))
            seedling(d, r['lh'][0] + 40, r['lh'][1] + 60)
            line(d, [(r['rh'][0] - 10, r['rh'][1] - 200), (r['rh'][0] - 10, 1860)], 14, WOOD)
        else:
            sky(d, 'day', 1150); ground(d, 1150)
            for name, x in (('priya', 220), ('marcus', 540), ('walt', 860)):
                c.cast(d, name, x, 1760, s=1.5, la=-150, ra=150, look=1, face='o', t=t)
            gate(d, 26, 1054, 1330, 1860)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .5), (2, .8), (3, .8), (4, .6), (5, .7), (6, .8), (7, .8), (8, .5), (9, .9), (10, .9),
                                   (11, .9), (12, .9), (13, .9), (14, .5), (15, .8), (16, .5), (17, .9), (18, .3), (18, .97)])
