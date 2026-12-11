"""The Extra Floor, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../010-extra-floor-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
display, cabin, LED = p1.display, p1.cabin, p1.LED

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 2, ['THE ELEVATOR', 'WENT TO 13'], 'FOLLOW FOR PART 3', 760
SCENES = [
    [('dramatic', "So my elevator stopped on a floor that doesn't exist."), ('dramatic', 'Thirteen.')],
    [('creeped out', 'The doors opened onto my own office.')],
    [('creeped out', 'Same desks.'), ('creeped out', 'Same plants.'), ('creeped out', 'Same coffee stain on the carpet.')],
    [('nervous', 'But every clock on the wall said 3:13.'), ('nervous', 'It was 9 PM.')],
    [('whispering', 'And someone was sitting at my desk.'), ('whispering', 'Typing.')],
    [('whispering', 'Same jacket as me.'), ('whispering', 'Same haircut.')],
    [('gasps', 'He stopped typing.'), ('gasps', 'And slowly turned around.')],
    [('scared', 'It was me.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
EERIE = (10, 40, 32, 150)  # floor 13: the office, but green and wrong
JACKET, MHAIR, SKIN = c.MSHIRT, c.MHAIR, (246, 236, 226)

def panels(i, t, T):
    if i == 0: return [(TOP, 'speed', (14, 14, 18), (24, 24, 30)), (BOT, 'speed', p1.STEEL3, p1.STEEL)]
    if i in (1, 2, 4, 6, 7): return [(ONE, 'office', (540, 900), EERIE)]
    if i == 3: return [(ONE, 'speed', (40, 60, 52), (52, 76, 66))]
    if i == 5: return [(TOP, 'office', (540, 900), EERIE), (BOT, 'speed', (40, 60, 52), (52, 76, 66))]
    return [(ONE, 'speed', (10, 30, 24), (16, 42, 34))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']],
            lambda: [g[0]['words'][5][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['words'][2][0]],
            lambda: [g[0]['words'][7][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][6][0], g[1]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][1][0]],
            lambda: [g[0]['t0'], g[1]['words'][2][0]],
            lambda: [g[0]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[0], 'beep')], 4: lambda: [(pp[1], 'beep')], 6: lambda: [(pp[1], 'whoosh')], 7: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def clock(d, x, y, r, hh=3, mm=13):
    circ(d, x, y, r, fill=(240, 240, 232), w=8)
    for k in range(12):
        a = k * math.pi / 6
        line(d, [(x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82), (x + math.sin(a) * r * 0.92, y - math.cos(a) * r * 0.92)], 4)
    am, ah = mm / 60 * 2 * math.pi, (hh + mm / 60) / 12 * 2 * math.pi
    line(d, [(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], 10)
    line(d, [(x, y), (x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78)], 6)
    circ(d, x, y, 8, fill=INK, w=0)

def desk_back(d, x, y, t, s=1.0, typing=True, turn=0.0):
    """The man at Hale's desk seen from behind: monitor glow, chair, grey jacket, brown hair. turn 0..1 squashes him as the chair swivels."""
    rrect(d, x - 260 * s, y - 420 * s, x + 260 * s, y - 120 * s, r=12, fill=(30, 34, 40), w=8)  # monitor
    rrect(d, x - 240 * s, y - 400 * s, x + 240 * s, y - 140 * s, r=6, fill=(150, 220, 200), w=0, outline=None)
    rrect(d, x - 340 * s, y - 120 * s, x + 340 * s, y - 80 * s, r=6, fill=(150, 104, 70), w=7)  # desk
    sq = 1 - 0.5 * math.sin(turn * math.pi)
    rrect(d, x - 150 * s * sq, y - 330 * s, x + 150 * s * sq, y + 120 * s, r=30, fill=(40, 40, 46), w=8)  # chair back
    rrect(d, x - 130 * s * sq, y - 300 * s, x + 130 * s * sq, y + 40 * s, r=40, fill=JACKET, w=8)  # shoulders
    hy = y - 360 * s
    d.ellipse([P(x - 84 * s), P(hy - 96 * s), P(x + 84 * s), P(hy + 84 * s)], fill=MHAIR, outline=INK, width=P(8))
    for sx in (-1, 1): circ(d, x + sx * 88 * s * (1 if sx < 0 else 1 - 1.2 * (1 - sq)), hy, 18 * s, fill=SKIN, w=6)  # ears; the right one slides in as he turns
    if typing:
        for sx in (-1, 1):
            k = math.sin(t * 22 + sx) * 6
            line(d, [(x + sx * 120 * s, y - 200 * s), (x + sx * 70 * s, y - 120 * s + k)], 22 * s, JACKET)

def coffee(d, x, y, k):
    if k > 0.05: d.ellipse([P(x - 110 * k), P(y - 34 * k), P(x + 110 * k), P(y + 34 * k)], fill=(120, 76, 40))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        display(d, 540, 560, 760, 420, '13', flicker=t < pp[0], t=t)
        gap = min(1, 0.45 + t / 3)
        p1.cabin(d, 26, 1026, 1054, 1860, gap=gap * 0.9, t=t)
        c.cast(d, 'hale', 170, 1850, s=1.0, la=-20, ra=-20, look=1, face='scared', t=t)
    elif i == 1:
        # he steps out onto a green, silent copy of his own floor
        k = min(1, t / 2.0)
        c.cast(d, 'hale', 200 + 200 * k, 1760, s=1.15, la=-20, ra=-20, look=1, face='worried', t=t, ll=-6 + 10 * math.sin(t * 8) * (k < 1), rl=6 - 10 * math.sin(t * 8) * (k < 1))
        if t > pp[0]: sign(d, 760, 700, 'MY OFFICE?', min(1, pop(t, pp[0])), 54, YEL, INK)
    elif i == 2:
        coffee(d, 700, 1720, min(1, pop(t, pp[2])))
        for j, (txt, x, y) in enumerate((('SAME DESKS', 300, 560), ('SAME PLANTS', 780, 760), ('SAME STAIN', 760, 1560))):
            if t > pp[j]: sign(d, x, y, txt, min(1, pop(t, pp[j])), 48, YEL, INK)
        c.cast(d, 'hale', 260, 1820, s=1.2, la=-20, ra=-20, look=1, face='worried', t=t)
    elif i == 3:
        # a wall of clocks, all stopped at 3:13; then his watch: 9:00 PM
        for j, (x, y, r) in enumerate(((270, 560, 140), (760, 620, 170), (420, 960, 120), (820, 1050, 110))):
            if t > pp[0] - 0.3 + 0.15 * j or j == 0: clock(d, x, y, r)
        if t > pp[0]: sign(d, 540, 1260, '3:13', min(1, pop(t, pp[0])), 80, RED, WHITE)
        if t > pp[1]:
            rrect(d, 300, 1460, 780, 1720, r=40, fill=(40, 40, 46), w=8)
            ctext(d, 540, 1590, '9:00 PM', 90, (120, 240, 160))
    elif i == 4:
        desk_back(d, 540, 1620, t, 1.25, typing=True)
        if t > pp[1]: starburst(d, 860, 820, min(1, pop(t, pp[1])) * 0.6, 'CLACK')
    elif i == 5:
        # top: the man's back (same jacket, same hair); bottom: Hale looks down at his own jacket
        desk_back(d, 540, 900, t, 0.9, typing=True)
        if t > pp[0]: sign(d, 820, 480, 'SAME JACKET', min(1, pop(t, pp[0])), 42, YEL, INK)
        if t > pp[1]: sign(d, 260, 480, 'SAME HAIR', min(1, pop(t, pp[1])), 42, YEL, INK)
        c.cast(d, 'hale', 540, 1850, s=1.2, la=-20, ra=-20, look=0, face='worried', t=t)
    elif i == 6:
        # the typing stops; the chair starts to swivel
        turn = min(1, max(0, (t - pp[1]) / 1.5))
        desk_back(d, 540, 1620, t, 1.25, typing=t < pp[0], turn=turn * 0.5)
    else:
        # the double's face, smiling: it's Hale
        # the double, turned round in Hale's chair at Hale's desk, smiling
        rrect(d, 120, 820, 960, 1240, r=12, fill=(30, 34, 40), w=8)  # his monitor behind him
        rrect(d, 140, 840, 940, 1220, r=6, fill=(150, 220, 200), w=0, outline=None)
        rrect(d, 330, 1040, 750, 1700, r=40, fill=(40, 40, 46), w=8)  # chair back
        c.cast(d, 'hale', 540, 1850, s=2.0, la=-20, ra=-20, look=0, face='smile', t=t)  # a calm smile is creepier than a scowl

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .8), (1, .9), (2, .95), (3, .95), (4, .9), (5, .95), (6, .9), (7, .5), (7, .97)])
