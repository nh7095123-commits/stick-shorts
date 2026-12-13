"""The 3 AM Delivery, Part 2 (comic style). Usage: make.py preview | render [--force]
Reuses Part 1's helpers (package, key, note, led, hale, hale_close, clipped, glow). New here: the storage hallway, unit 4B's door, the presents."""
import sys, os, math, random, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('p1', os.path.join(HERE, '..', '014-3am-delivery-p1', 'make.py'))
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)
from_p1 = ('package', 'key', 'note', 'led', 'hale', 'hale_close', 'clipped', 'glow', 'STEP', 'BRASS', 'BRASS_D')
package, key, note, led, hale, hale_close, clipped, glow, STEP, BRASS, BRASS_D = (getattr(p1, n) for n in from_p1)

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ['EVERY TAG', 'SAID MY NAME'], 'FOLLOW FOR PART 3', 1640
SCENES = [
    [('nervous', 'So someone has been leaving old brass keys at my door every night at 3:07 AM.')],
    [('dramatic whisper', 'Last night it was seven keys, and a note: "It\'s time."')],
    [('determined', 'So I tried them on every lock in my building.')],
    [('creeped out', "The seventh one opened a door in the basement I'd never noticed."), ('creeped out', 'Storage unit 4B.')],
    [('gasps', 'Inside were hundreds of wrapped presents, floor to ceiling.')],
    [('dramatic whisper', 'And every single tag said "Hale."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
HALL = 'storage_hall_night'   # apartment-building basement corridor (new 12-13); the back wall is plain until 4B is "noticed"
DOOR = (548, 1027)            # unit 4B: centre-bottom on the hall's back wall (background coordinates)
METAL, METAL_D, PLATE = (126, 132, 142), (86, 92, 102), (250, 206, 40)
PAPER_COLS = [((200, 48, 52), (240, 196, 70)), ((36, 130, 78), (226, 60, 56)), ((226, 178, 58), (196, 40, 48)), ((40, 130, 78), (240, 196, 70))]

# ---------- props new in part 2 ----------
def present(d, x, y, w, h, i, k=1.0, tag=False, tag_s=1.0):
    """A wrapped present standing on y (its bottom), paper and ribbon by index i; tag: a white HALE tag on a string."""
    if k <= 0.05: return
    w, h = w * k, h * k
    paper, rib = PAPER_COLS[i % len(PAPER_COLS)]
    rrect(d, x - w / 2, y - h, x + w / 2, y, r=4, fill=paper, w=6)
    rrect(d, x - w * 0.08, y - h, x + w * 0.08, y, r=0, fill=rib, w=3)
    rrect(d, x - w / 2, y - h * 0.58, x + w / 2, y - h * 0.42, r=0, fill=rib, w=3)
    for sx in (-1, 1):  # bow
        c.poly(d, [(x, y - h), (x + sx * w * 0.22, y - h - h * 0.22), (x + sx * w * 0.24, y - h + h * 0.04)], rib, 4)
    if tag:
        ts = tag_s * k
        tx, ty = x + w * 0.22, y - h * 0.3
        line(d, [(x + w * 0.05, y - h * 0.95), (tx, ty - 20 * ts)], 3, WHITE)
        rrect(d, tx - 50 * ts, ty - 22 * ts, tx + 50 * ts, ty + 22 * ts, r=6 * ts, fill=WHITE, w=4)
        ctext(d, tx, ty, 'HALE', 30 * ts, INK)

def stack(box, seed, rows=None):
    """Presents packed floor to ceiling inside box (screen coords): a list of (row, x, y, w, h, i)."""
    rnd = random.Random(seed); x0, y0, x1, y1 = box; out = []; y, row = y1, 0
    while y > y0 + 20 and (rows is None or row < rows):
        h = rnd.uniform(90, 130); x = x0 - rnd.uniform(0, 60)
        while x < x1:
            w = rnd.uniform(110, 170); out.append((row, x + w / 2, y, w - 8, h, rnd.randrange(4))); x += w
        y -= h + 28; row += 1
    return out

def presents_in(d, box, seed, t=99, t0=0, step=0.12, tags=0.0):
    """Fill box with presents, popping in row by row from the floor up from t0; tags = share of them with a HALE tag."""
    items = stack(box, seed)
    def draw(ld):
        for j, (row, x, y, w, h, i) in enumerate(items):
            k = min(1, pop(t, t0 + row * step))
            present(ld, x, y, w, h, i, k, tag=(j * 7 % 10) < tags * 10, tag_s=0.8)
    clipped(d, box, draw)

def unit_door(d, x, yb, w, h, ajar=0.0, t=99, light=1.0):
    """Unit 4B: grey metal door in a frame, yellow 4B plate. ajar 0..1 swings it open (hinge on the left) onto presents and warm light."""
    rrect(d, x - w / 2 - 16, yb - h - 16, x + w / 2 + 16, yb, r=4, fill=METAL_D, w=7)  # frame
    if ajar > 0.02:
        rrect(d, x - w / 2, yb - h, x + w / 2, yb, r=0, fill=(40, 28, 20), w=4)
        presents_in(d, (x - w / 2 + 4, yb - h + 4, x + w / 2 - 4, yb - 4), 7, tags=0.5)
        glow(d, x, yb - h * 0.55, w * 0.9, (255, 214, 130), light * ajar)
        lw = w * (1 - 0.82 * ajar)  # the leaf, seen turning toward us
        c.poly(d, [(x - w / 2, yb - h), (x - w / 2 + lw, yb - h - 26 * ajar), (x - w / 2 + lw, yb + 26 * ajar), (x - w / 2, yb)], METAL, 7)
        pw = min(lw * 0.7, 90)
        if pw > 20:
            rrect(d, x - w / 2 + lw / 2 - pw / 2, yb - h * 0.78, x - w / 2 + lw / 2 + pw / 2, yb - h * 0.66, r=5, fill=PLATE, w=4)
            ctext(d, x - w / 2 + lw / 2, yb - h * 0.72, '4B', 40 * pw / 90, INK)
    else:
        rrect(d, x - w / 2, yb - h, x + w / 2, yb, r=0, fill=METAL, w=7)
        for j in range(4): line(d, [(x - w * 0.3, yb - 40 - j * 18), (x + w * 0.3, yb - 40 - j * 18)], 5, METAL_D)  # vents
        circ(d, x + w * 0.36, yb - h * 0.45, 12, fill=(200, 200, 206), w=5)  # handle
        rrect(d, x - 45, yb - h * 0.78, x + 45, yb - h * 0.66, r=5, fill=PLATE, w=4)
        ctext(d, x, yb - h * 0.72, '4B', 40, INK)

def key_ring(d, x, y, n, t, pp, s=1.0):
    """An iron ring with up to seven brass keys hanging from it; key j pops at pp[j]."""
    circ(d, x, y, 70 * s, fill=None, outline=(70, 70, 80), w=14 * s)
    for j in range(n):
        a = 90 + (j - 3) * 22
        kx, ky = x + 70 * s * math.cos(math.radians(a)), y + 70 * s * math.sin(math.radians(a))
        key(d, kx, ky + 30 * s, 0.75 * s, ang=a, k=min(1, pop(t, pp[j])), shine=(j == 6))

def x_mark(d, x, y, k):
    if k <= 0.05: return
    sign(d, x, y, 'NOPE', k, 44, RED, WHITE)

# ---------- this part ----------
def panels(i, t, T):
    if i == 0: return [(TOP, HALL, (548, 600), None, 1.05), (BOT, 'his_door_night', (540, 1180), None, 1.05)]
    if i == 1: return [(TOP, 'speed', (40, 34, 60), (58, 50, 84)), (BOT, 'speed', (70, 52, 40), (92, 70, 54))]
    if i == 2: return [(TOP, 'his_door_night', (620, 1000), None, 1.05), (BOT, HALL, (300, 980), None, 1.05)]
    if i == 3: return [(ONE, HALL, (548, 1000), None, 1.12)]
    if i == 4: return [(ONE, 'speed', (52, 34, 26), (66, 44, 34))]
    return [(TOP, 'speed', (70, 30, 36), (96, 42, 48)), (BOT, 'speed', (40, 34, 60), (58, 50, 84))]

def pops(i, T):
    g = T['segs']; W_ = lambda s, n: g[s]['words'][n][0]
    return [lambda: [W_(0, 7), W_(0, 10), W_(0, 14)],                       # keys, door, 3:07
            lambda: [W_(0, 4) + 0.06 * j for j in range(7)] + [W_(0, 9)],  # seven keys on the ring, the note
            lambda: [W_(0, 2), W_(0, 5), W_(0, 6), W_(0, 9)],               # tried, every, lock, building
            lambda: [W_(0, 1), W_(0, 3), W_(0, 8), W_(1, 2)],               # seventh, opened, basement, 4B
            lambda: [W_(0, 0), W_(0, 2), W_(0, 6)],                         # inside, hundreds, floor
            lambda: [W_(0, 1), W_(0, 3), W_(0, 5)]][i]()                    # every, tag, Hale

def sfx(i, T):
    pp = pops(i, T)
    return {3: lambda: [(pp[1] - 0.1, 'creak')], 4: lambda: [(0.05, 'whoosh')]}.get(i, list)()

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: unit 4B swung open on a wall of presents tagged HALE, Hale gasping beside it; below, the package and keys at his door
        x, yb = c.MAP[0](*DOOR)
        unit_door(d, x, yb, 300, 520, ajar=min(1, 0.55 + t / 2), t=t)
        hale(d, 930, 990, 0.9, t, 'o' if t < 1.6 else f, look=-1, la=-150, ra=4, lean=-6)
        sx, sy = c.MAP[1](*STEP)
        package(d, sx + 40, sy, 1.0, open_=True)
        for j in range(3): key(d, sx - 10 + j * 50, sy - 150, 0.6, ang=-70 + j * 20, k=min(1, pop(t, pp[0] + 0.08 * j)))
        if t > pp[2]: led(d, 790, 1200, '3:07 AM', min(1, pop(t, pp[2])))
        if t > pp[1]: sign(d, 790, 1420, 'EVERY NIGHT', min(1, pop(t, pp[1])), 48, YEL, INK)
    elif i == 1:
        # the ring: seven brass keys clink on one by one; below, Hale holds up the note
        key_ring(d, 540, 520, 7, t, pp[:7], 1.5)
        if t > pp[6] + 0.3: starburst(d, 850, 820, min(1, pop(t, pp[6] + 0.3)) * 0.7, 'SEVEN')
        hale_close(d, BOT, 300, 1400, 1.7, t, f, look=1, la=-10, ra=-130)
        if t > pp[7]: note(d, 740, 1300, k=min(1, pop(t, pp[7], 0.4)), tilt=3 * math.sin(t * 9))
    elif i == 2:
        # trying every lock: his own door, then the basement doors; NOPE after NOPE
        hx, hy = c.MAP[0](700, 1330)
        r = hale(d, hx, hy, 1.0, t, f, look=1, la=-30, ra=-70)
        key(d, r['rh'][0] + 10, r['rh'][1] - 10, 0.5, ang=-20)
        if t > pp[0]: x_mark(d, 330, 520, min(1, pop(t, pp[0])))
        bx, by = c.MAP[1](110, 1180)
        r = hale(d, bx + 210, by + 140, 1.0, t, f, look=-1, la=-70, ra=30)
        key(d, r['lh'][0] - 10, r['lh'][1] - 10, 0.5, ang=200)
        for j, (xx, yy) in enumerate([(220, 1240), (760, 1320), (560, 1500)]):
            if t > pp[j + 1]: x_mark(d, xx, yy, min(1, pop(t, pp[j + 1])))
    elif i == 3:
        # the door nobody noticed: grey metal, 4B; the seventh key turns, CLICK, it swings open on warm light
        x, yb = c.MAP[0](*DOOR)
        ajar = 0 if t < pp[1] else min(0.6, (t - pp[1]) / 1.5)
        unit_door(d, x, yb, 300, 520, ajar=ajar, t=t, light=0.7)
        r = hale(d, 280, 1660, 1.3, t, f, look=1, la=-20, ra=-30, lean=6)
        key(d, r['rh'][0] + 12, r['rh'][1] - 6, 0.7, ang=-10)
        if t > pp[1]: starburst(d, x + 230, yb - 420, min(1, pop(t, pp[1])) * 0.8, 'CLICK!')
        if t > pp[2]: sign(d, 760, 1440, 'NEVER SAW IT', min(1, pop(t, pp[2])), 46, YEL, INK)
        if t > pp[3]: sign(d, 760, 1300, 'UNIT 4B', min(1, pop(t, pp[3])), 60, RED, WHITE)
    elif i == 4:
        # inside 4B: presents rise floor to ceiling around him; he's tiny in the middle
        presents_in(d, (26, 60, 1054, 1860), 11, t, t0=pp[0] - 0.1, step=0.18, tags=0.3)
        glow(d, 540, 1250, 420, (255, 220, 150), 0.6)
        hale(d, 540, 1700, 1.15, t, 'o' if t > pp[0] else f, look=0, la=-140, ra=140)
        if t > pp[1]: sign(d, 540, 1010, 'HUNDREDS', min(1, pop(t, pp[1])), 64, RED, WHITE)
    else:
        # close on the tags: HALE, HALE, HALE; below, Hale whispering
        for j, (xx, yy, s) in enumerate([(300, 620, 2.0), (760, 520, 1.6), (560, 900, 1.8)]):
            k = min(1, pop(t, pp[j]))
            if k > 0.05:
                line(d, [(xx - 60 * s, yy - 120 * s), (xx - 40 * s * k, yy - 30 * s * k)], 6, WHITE)
                rrect(d, xx - 90 * s * k, yy - 40 * s * k, xx + 90 * s * k, yy + 40 * s * k, r=10 * k, fill=WHITE, w=6)
                circ(d, xx - 70 * s * k, yy, 7 * s * k, fill=(40, 34, 60), w=3)
                ctext(d, xx + 6 * s * k, yy, 'HALE', 50 * s * k, INK)
        hale_close(d, BOT, 540, 1300, 1.9, t, f, look=0, la=-10, ra=10)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .6), (1, .9), (2, .9), (3, .3), (3, .9), (4, .9), (5, .5), (5, .99)])
