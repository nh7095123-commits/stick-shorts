"""The Stop I Never Added, Part 3, the ending (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p2', HERE + '/../009-alder-lane-p2/make.py'); p2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p2)
gps, mia_car, walt_with_torch, tree, eyes, EYES, clip_edges = p2.gps, p2.mia_car, p2.walt_with_torch, p2.tree, p2.eyes, p2.EYES, p2.clip_edges

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6  # tail: the comment prompt
PART, HOOK, END_CARD, END_Y = 3, ['TWENTY EYES', 'IN THE DARK'], 'KEEP FEEDING THEM?', 980
SCENES = [
    [('nervous', 'So twenty pairs of glowing eyes were coming at me in the dark.')],
    [('gasps', 'And then one of them meowed.')],
    [('laughing', 'Cats.'), ('laughing', 'Twenty stray cats.')],
    [('warm', 'Ray fed them right here, every night at 9:40, for six years.'), ('warm', 'Then he moved to Florida and sold his car.'), ('warm', 'To me.')],
    [('amused', 'The cats never came for Ray.'), ('amused', 'They came for the sound of his engine.'), ('amused', 'Which is now my engine.')],
    [('cheerful sarcasm', 'So now, every night at 9:40, I feed twenty cats on Alder Lane.')],
    [('gasps', 'And last night, the GPS added a new stop.'), ('gasps', 'Pet store.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
DARK, DARK2, NIGHT = (8, 12, 20), (13, 19, 30), (6, 10, 36, 90)
FUR = [(240, 150, 60), (60, 60, 66), (236, 236, 230), (150, 110, 80), (200, 200, 206), (250, 200, 150), (110, 80, 60), (30, 30, 34)]

def panels(i, t, T):
    if i in (0, 1): return [(ONE, 'speed', DARK, DARK2)]
    if i == 3: return [(TOP, 'neighbor_night', (540, 1300), NIGHT, 1.05), (BOT, 'speed', (14, 18, 34), (22, 28, 48))]
    if i == 6: return [(ONE, 'speed', (14, 18, 34), (22, 28, 48))]
    return [(ONE, 'neighbor_night', (540, 1300), NIGHT, 1.05)]

def pops(i, T):
    g = T['segs']
    return [lambda: [0.05],
            lambda: [g[0]['words'][5][0]],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[0]['words'][8][0], g[1]['words'][4][0], g[1]['words'][6][0], g[2]['t0']],
            lambda: [g[1]['words'][4][0], g[2]['words'][4][0]],
            lambda: [g[0]['words'][5][0], g[0]['words'][10][0]],
            lambda: [g[0]['words'][7][0], g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'beep')], 2: lambda: [(pp[1], 'whoosh')], 4: lambda: [(pp[0], 'whoosh')],
            6: lambda: [(pp[0], 'beep'), (pp[1], 'beep')]}.get(i, list)()

# ---------- props ----------
def cat(d, x, y, s, col, t, look=1, sit=True, seed=0):
    """A simple comic cat, sitting (or trotting), facing left (-1) or right (1)."""
    bob = math.sin(t * 6 + seed) * 4 * s if not sit else 0
    tail = math.sin(t * 3 + seed) * 20
    line(d, [(x - look * 50 * s, y - 20 * s), (x - look * 90 * s, y - 70 * s + tail * s * 0.5), (x - look * 70 * s, y - 120 * s)], 14 * s, INK)
    line(d, [(x - look * 50 * s, y - 20 * s), (x - look * 90 * s, y - 70 * s + tail * s * 0.5), (x - look * 70 * s, y - 120 * s)], 8 * s, col)
    d.ellipse([P(x - 60 * s), P(y - (110 if sit else 80) * s + bob), P(x + 60 * s), P(y)], fill=col, outline=INK, width=P(6 * s))
    hx, hy = x + look * 34 * s, y - (120 if sit else 90) * s + bob
    for ex in (-1, 1):
        c.poly(d, [(hx + ex * 34 * s, hy - 20 * s), (hx + ex * 26 * s, hy - 62 * s), (hx + ex * 6 * s, hy - 36 * s)], col, 5 * s)
    circ(d, hx, hy, 40 * s, fill=col, w=6 * s)
    for ex in (-1, 1):
        d.ellipse([P(hx + ex * 15 * s - 8 * s), P(hy - 10 * s), P(hx + ex * 15 * s + 8 * s), P(hy + 6 * s)], fill=(190, 230, 90), outline=INK, width=P(3 * s))
        line(d, [(hx + ex * 15 * s, hy - 7 * s), (hx + ex * 15 * s, hy + 3 * s)], 3 * s)
    c.poly(d, [(hx - 6 * s, hy + 10 * s), (hx + 6 * s, hy + 10 * s), (hx, hy + 17 * s)], (240, 120, 140), 2 * s)
    for ex in (-1, 1):
        for k in (-1, 1): line(d, [(hx + ex * 18 * s, hy + 16 * s), (hx + ex * 52 * s, hy + 10 * s + k * 8 * s)], 2 * s)

def bowl(d, x, y, full=True):
    d.chord([P(x - 60), P(y - 40), P(x + 60), P(y + 40)], 0, 180, fill=(220, 60, 60), outline=INK, width=P(6))
    if full:
        for j in range(5): circ(d, x - 36 + j * 18, y - 4, 10, fill=(170, 110, 60), w=3)

def food_bag(d, x, y, tilt=0):
    c.poly(d, [(x - 60, y - 90), (x + 60, y - 90 + tilt), (x + 70, y + 80 + tilt), (x - 70, y + 80)], (60, 140, 200), 7)
    ctext(d, x, y - 10 + tilt / 2, 'CAT', 40, WHITE); ctext(d, x, y + 34 + tilt / 2, 'FOOD', 34, YEL)

RING = [(170, 1700), (330, 1760), (900, 1700), (760, 1780), (110, 1480), (960, 1480), (250, 1440), (820, 1420), (540, 1760), (420, 1520)]

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # the dark woods: twenty eyes creep closer
        for x, y, h in ((120, 1300, 900), (960, 1350, 1000), (330, 1150, 700), (760, 1100, 750)): tree(d, x, y, h)
        k = min(1, 0.7 + t / 8)
        for j, (x, y) in enumerate(EYES): eyes(d, 540 + (x - 540) * (1.15 - 0.15 * k), y + 120 * (k - 0.7), k, t, j)
        c.cast(d, 'mia', 540, 1850, s=1.4, la=-150, ra=-150, look=0, face='scared', t=t)
        clip_edges(d)
    elif i == 1:
        # close: one pair of eyes... then the flashlight clicks on: a cat, mid-meow
        if t < pp[0]:
            eyes(d, 540, 900, 1.6, t, 1)
        else:
            d.ellipse([P(140), P(480), P(940), P(1340)], fill=(255, 246, 190, 140))
            cat(d, 520, 1300, 3.0, FUR[0], t)
            starburst(d, 800, 560, min(1, pop(t, pp[0])) * 1.2, 'MEOW!')
    elif i == 2:
        # Walt's light on: cats everywhere, she bursts out laughing
        walt_with_torch(d, 900, 1640, 1.0, 150, 420, 18, fc='smile', look=-1, t=t, left=True)  # beam down at the cats, away from her face
        c.cast(d, 'mia', 330, 1640, s=1.1, la=-60, ra=-60, look=1, face='big', t=t)
        n = 4 if t < pp[1] else len(RING)
        for j, (x, y) in enumerate(RING[:n]):
            k = min(1, pop(t, pp[0] if j < 4 else pp[1] + 0.08 * (j - 4)))
            if k > 0.05: cat(d, x, y + 60, 0.7 * k, FUR[j % len(FUR)], t, look=1 if x < 540 else -1, seed=j)
        if t > pp[1]: sign(d, 540, 700, 'x20', min(1, pop(t, pp[1])), 70, YEL, INK)
    elif i == 3:
        # top: Ray's routine (Walt shows how: the bag, the bowls, 9:40); bottom: Florida, the SOLD car, and "to me"
        food_bag(d, 300, 640, tilt=-20 * math.sin(t * 3))
        for j, x in enumerate((520, 700, 880)):
            bowl(d, x, 900, True)
            cat(d, x, 860, 0.55, FUR[j + 2], t, look=-1, seed=j)
        if t > pp[0]: sign(d, 780, 640, '9:40 PM', min(1, pop(t, pp[0])), 56, YEL, INK)
        if t > pp[1]: sign(d, 300, 1200, 'FLORIDA', min(1, pop(t, pp[1])), 56, (255, 160, 60), INK)
        mia_car(d, 640, 1820, t, f, drive=False)
        if t > pp[2]: sign(d, 760, 1320, 'SOLD!', min(1, pop(t, pp[2])), 60, RED, WHITE)
        if t > pp[3]: c.cast(d, 'mia', 230, 1840, s=0.95, la=-20, ra=-120, look=1, face='big', t=t)  # points at herself: to me
    elif i == 4:
        # her engine starts; cats come running from the trees to the car
        mia_car(d, 540, 1800, t, 'smile', drive=True)
        if t > pp[0]: starburst(d, 860, 1250, min(1, pop(t, pp[0])) * 0.6, 'VROOM')
        for j, (x0, y0) in enumerate(((60, 1300), (1000, 1280), (200, 1220), (900, 1200), (520, 1160))):
            u = min(1, max(0, (t - pp[0] - 0.15 * j) / 1.4))
            if u <= 0: continue
            x, y = x0 + (540 + (j - 2) * 120 - x0) * u, y0 + (1560 - y0) * u
            cat(d, x, y, 0.6, FUR[(j + 3) % len(FUR)], t, look=1 if x0 < 540 else -1, sit=u >= 1, seed=j)
    elif i == 5:
        # every night at 9:40: she pours food, twenty cats crowd round
        p = c.cast(d, 'mia', 380, 1700, s=1.1, la=-20, ra=60, look=1, face='smug', t=t)
        food_bag(d, p['rh'][0] + 70, p['rh'][1] - 20, tilt=40)
        for j, x in enumerate((640, 820)): bowl(d, x, 1760)
        for j, (x, y) in enumerate(RING):
            if 330 < x < 460: continue  # keep clear of her
            cat(d, x, y + 40, 0.55, FUR[j % len(FUR)], t, look=1 if x < 540 else -1, seed=j)
        if t > pp[0]: sign(d, 760, 640, '9:40 PM', min(1, pop(t, pp[0])), 56, YEL, INK)
        if t > pp[1]: sign(d, 300, 800, 'ALDER LN', min(1, pop(t, pp[1])), 50, (60, 140, 90), WHITE)
    else:
        # the GPS: a new stop appears... PET STORE
        banner = ['NEW STOP ADDED'] if t < pp[1] else ['NEW STOP:', 'PET STORE']
        gps(d, 140, 380, 940, 1000, t, banner=banner if t > pp[0] else None, bcol=YEL if t > pp[1] else (255, 150, 40))
        c.cast(d, 'mia', 540, 1850, s=1.4, la=-20, ra=-20, look=0, face='o' if t > pp[1] else 'flat', t=t)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .7), (1, .3), (1, .9), (2, .9), (3, .6), (3, .95), (4, .9), (5, .9), (6, .9), (6, .99)])
