"""The HOA President Stole My Packages, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../011-porch-thief-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
box, cam_frame, KAREN, BOX = p1.box, p1.cam_frame, p1.KAREN, p1.BOX

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 2, ['SO I MAILED THE', 'THIEF A TRAP'], 'FOLLOW FOR PART 3', 520
SCENES = [
    [('determined', 'My neighbor Karen, the HOA president, kept stealing my packages.')],
    [('determined', 'So I ordered one more.'), ('determined', 'A big box.'), ('determined', 'Fragile. Do not shake.')],
    [('sly', 'Inside? A GPS tracker.')],
    [('whispering', 'Karen took it within the hour.')],
    [('curious', "The tracker didn't stop at her house."), ('curious', 'It went across town.'), ('curious', 'To a storage unit.')],
    [('shocked', 'I drove there.'), ('shocked', 'The door was half open.'), ('shocked', 'Inside were boxes.'), ('shocked', 'Hundreds of them.'),
     ('shocked', 'Every name on our street.')],
    [('gasps', 'Then headlights pulled in behind me.'), ('gasps', 'It was Karen.')],
]
ONE = (26, 60, 1054, 1860)
NIGHT = (8, 12, 40, 150)
NAMES = ['MIA', 'JONES', 'PATEL', 'KIM', 'LOPEZ', 'SMITH', 'NGUYEN', 'BROWN', 'DIAZ', 'LEE', 'KHAN', 'CRUZ']

def panels(i, t, T):
    if i == 0: return [(ONE, 'porch_dawn', (540, 1000))]
    if i == 3: return [(ONE, 'porch_dawn', (540, 1000), p1.CAM)]
    if i == 4: return [(ONE, 'speed', (220, 226, 214), (232, 238, 226))]
    if i in (5, 6): return [(ONE, 'speed', (30, 32, 44), (40, 42, 56))]
    return [(ONE, 'speed', (230, 220, 200), (240, 232, 214))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][4][0]],
            lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['t0'], g[2]['t0']],
            lambda: [g[1]['t0'], g[2]['t0'], g[4]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[0], 'beep')], 4: lambda: [(pp[1], 'beep')], 6: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def stamp(d, x, y, txt, k, col=RED, rot=0):
    if k > 0.05: sign(d, x, y, txt, k, 46, WHITE, col)

def tracker(d, x, y, t, k=1.0):
    rrect(d, x - 90 * k, y - 60 * k, x + 90 * k, y + 60 * k, r=16, fill=(40, 42, 48), w=7)
    circ(d, x + 50 * k, y - 20 * k, 12 * k, fill=(80, 230, 120) if int(t * 3) % 2 else (40, 120, 60), w=3)
    ctext(d, x - 10 * k, y + 16 * k, 'GPS', int(36 * k), WHITE)

def town_map(d, x0, y0, x1, y1, u, t):
    """A phone map: a street grid, her house, and the tracker's dot travelling to a storage unit."""
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(232, 236, 226))
    for k in range(1, 6):
        line(d, [(x0, y0 + (y1 - y0) * k / 6), (x1, y0 + (y1 - y0) * k / 6)], 14, WHITE)
        line(d, [(x0 + (x1 - x0) * k / 6, y0), (x0 + (x1 - x0) * k / 6, y1)], 14, WHITE)
    hx, hy = x0 + (x1 - x0) / 6, y1 - (y1 - y0) / 6
    sx, sy = x1 - (x1 - x0) / 6, y0 + (y1 - y0) / 6
    c.poly(d, [(hx - 40, hy), (hx, hy - 40), (hx + 40, hy), (hx + 40, hy + 34), (hx - 40, hy + 34)], (240, 170, 80), 5)  # her street
    rrect(d, sx - 60, sy - 30, sx + 60, sy + 40, r=4, fill=(150, 156, 170), w=5)  # storage unit
    path = [(hx, hy), (hx, (hy + sy) / 2), (sx, (hy + sy) / 2), (sx, sy)]
    line(d, path, 8, (60, 120, 220))
    seg = u * 3; j = min(2, int(seg)); f = seg - j
    px = path[j][0] + (path[j + 1][0] - path[j][0]) * f; py = path[j][1] + (path[j + 1][1] - path[j][1]) * f
    circ(d, px, py, 26 + 6 * math.sin(t * 6), fill=(60, 120, 220), w=6)

def storage(d, open_k, t, names_k=0.0):
    """A row of roll-up storage doors at night; the middle one half open, stacked with boxes."""
    d.rectangle([P(26), P(640), P(1054), P(1640)], fill=(170, 172, 180))
    for j, x in enumerate((60, 380, 700)):
        rrect(d, x, 800, x + 320, 1640, r=4, fill=(120, 124, 134), w=7)
        if j == 1:
            top = 800 + 420 * open_k
            d.rectangle([P(x + 8), P(top), P(x + 312), P(1632)], fill=(24, 24, 30))
            for r in range(5):
                for k in range(3):
                    bx, by = x + 60 + k * 100, 1620 - r * 90
                    if by - 80 > top:
                        rrect(d, bx - 46, by - 80, bx + 46, by, r=4, fill=BOX, w=4)
                        if names_k > 0: ctext(d, bx, by - 40, NAMES[(r * 3 + k) % len(NAMES)], 20, INK)
            for k in range(0, 420, 40): line(d, [(x + 8, 800 + k * open_k), (x + 312, 800 + k * open_k)], 4, (90, 94, 104))
        else:
            for k in range(0, 840, 40): line(d, [(x + 8, 800 + k), (x + 312, 800 + k)], 4, (90, 94, 104))
    d.rectangle([P(26), P(1640), P(1054), P(1860)], fill=(70, 72, 80))
    ctext(d, 540, 720, 'U-STORE-IT', 70, (240, 200, 60))

def headlights(d, k):
    if k <= 0.05: return
    x = -360 + 400 * k  # a car noses in from the left
    rrect(d, x, 1500, x + 380, 1720, r=40, fill=(60, 64, 76), w=7)
    rrect(d, x + 40, 1420, x + 280, 1520, r=30, fill=(40, 44, 54), w=7)
    for wx in (x + 80, x + 300): circ(d, wx, 1730, 48, fill=(24, 24, 28), w=6)
    for r, col in ((110, (255, 240, 150)), (70, (255, 250, 200)), (40, WHITE)): circ(d, x + 360, 1590, r, fill=col, outline=None, w=0)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # the setup, for anyone new: Karen strolling off with another of Mia's boxes
        go = min(1, t / 3.0)
        p = c.girl(d, 300 + 400 * go, 1740, s=1.2, la=-30, ra=-20, look=1, face='smug', t=t, **KAREN)
        box(d, p['lh'][0] - 20, p['lh'][1] + 110, 0.7)
        if t > pp[0]: sign(d, 540, 760, 'HOA PRESIDENT', min(1, pop(t, pp[0])), 54, (60, 120, 200), WHITE)
    elif i == 1:
        # the decoy: one more box, big, FRAGILE
        box(d, 540, 1500, 2.4, label='MIA')
        stamp(d, 380, 1060, 'FRAGILE', min(1, pop(t, pp[0])))
        stamp(d, 540, 1620, 'DO NOT SHAKE', min(1, pop(t, pp[1])))
        c.cast(d, 'mia', 160, 1840, s=0.9, la=-20, ra=60, look=1, face='smug', t=t)
    elif i == 2:
        # what's inside: a blinking GPS tracker
        box(d, 540, 1600, 2.0, label='MIA')
        tracker(d, 540, 1050, t, min(1, pop(t, pp[0])) * 1.6)
        if t > pp[0]: sign(d, 540, 700, 'GPS TRACKER', min(1, pop(t, pp[0])), 56, YEL, INK)
    elif i == 3:
        # doorbell cam: she takes it within the hour
        p = c.girl(d, 500, 1740, s=1.2, la=-30, ra=-20, look=0, face='smug', t=t, **KAREN)
        box(d, p['lh'][0] - 20, p['lh'][1] + 110, 0.9)
        if t > pp[0]: sign(d, 780, 900, '47 MIN LATER', min(1, pop(t, pp[0])), 46, YEL, INK)
        for k in range(4): rrect(d, 26 + k * 10, 60 + k * 10, 1054 - k * 10, 1860 - k * 10, r=120, fill=None, outline=(20, 20, 24), w=18)
        if int(t * 2) % 2: circ(d, 110, 1740, 16, fill=RED, outline=None, w=0)
        ctext(d, 140, 1740, 'REC  3:47 PM', 40, WHITE, anchor='lm', stroke=4)
    elif i == 4:
        # the map: the dot leaves Karen's street and crosses town to a storage unit
        u = min(1, max(0, (t - pp[0]) / max(0.5, T['dur'] - 1.2)))
        town_map(d, 120, 420, 960, 1460, u, t)
        if t > pp[1]: sign(d, 760, 360 + 200, 'STORAGE UNIT', min(1, pop(t, pp[1])), 46, RED, WHITE)
        c.cast(d, 'mia', 540, 1850, s=0.95, la=-20, ra=-20, look=0, face='o' if t > pp[1] else 'flat', t=t)
    elif i == 5:
        # the storage unit: the door rolls up on hundreds of boxes with everyone's names
        storage(d, min(1, max(0, (t - pp[0]) / 1.2)), t, names_k=1 if t > pp[2] else 0)
        c.cast(d, 'mia', 900, 1840, s=1.0, la=-20, ra=-20, look=-1, face='o' if t > pp[1] else 'worried', t=t)
        if t > pp[2]: sign(d, 540, 560, 'EVERY NAME ON OUR STREET', min(1, pop(t, pp[2])), 40, YEL, INK)
    else:
        # headlights swing in behind her; Karen steps into the light
        storage(d, 1, t, names_k=1)
        headlights(d, min(1, pop(t, pp[0])))
        c.cast(d, 'mia', 880, 1840, s=1.0, la=-150, ra=-150, look=-1, face='scared', t=t)
        if t > pp[1]: c.girl(d, 580, 1840, s=1.05, la=-20, ra=-20, look=1, face='smug', t=t, **KAREN)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .95), (2, .9), (3, .9), (4, .9), (5, .95), (6, .5), (6, .97)])
