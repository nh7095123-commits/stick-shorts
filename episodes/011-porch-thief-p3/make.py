"""The HOA President Stole My Packages, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(n, d):
    s = importlib.util.spec_from_file_location(n, HERE + '/../' + d + '/make.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
p1, p2 = _load('p1', '011-porch-thief-p1'), _load('p2', '011-porch-thief-p2')
box, KAREN, storage, headlights = p1.box, p1.KAREN, p2.storage, p2.headlights

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 3, ['I FOUND 211', 'STOLEN PACKAGES'], 'WOULD YOU VOTE HER OUT?', 560
SCENES = [
    [('determined', 'I tracked my stolen packages to a storage unit.'), ('gasps', 'And the HOA president who stole them just pulled in behind me.')],
    [('angry', 'Karen got out and said, "You\'re trespassing."')],
    [('smug', 'I said, "Smile. There\'s a camera."')],
    [('smug', 'She looked up.'), ('smug', 'Then she looked behind her.'), ('smug', 'Because the police were already pulling in.'),
     ('smug', "I'd called them from the highway.")],
    [('shocked', '211 stolen packages.'), ('shocked', '40 neighbors.')],
    [('happy', 'At the next HOA meeting, they voted her out.'), ('happy', 'And then they voted me in.')],
    [('smug', 'First rule as HOA president:'), ('smug', 'no more fines for telling the truth.')],
]
ONE = (26, 60, 1054, 1860)
# one-off neighbors for the meeting: new faces, not reused from other stories
NEIGHBORS = [
    ('girl', dict(skin=(150, 100, 70), hair='curly', hair_col=(30, 24, 22), shirt=(90, 170, 120), bottom='pants', bottom_col=(60, 60, 80), clip=None, pearls=False)),
    ('guy', dict(skin=(236, 200, 170), hair='bald', hair_col=(150, 150, 150), shirt=(200, 120, 60), top='sweater', specs=True)),
    ('girl', dict(skin=(226, 186, 150), hair='ponytail', hair_col=(120, 60, 30), shirt=(120, 130, 220), bottom='skirt', bottom_col=(70, 70, 90), clip=None, pearls=False, specs=True)),
    ('guy', dict(skin=(110, 72, 50), hair='buzz', hair_col=(20, 20, 20), shirt=(230, 230, 230), top='tee', freckles=False)),
]

def panels(i, t, T):
    if i <= 3: return [(ONE, 'speed', (30, 32, 44), (40, 42, 56))]
    if i == 4: return [(ONE, 'speed', (240, 220, 170), (250, 232, 186))]
    return [(ONE, 'speed', (214, 226, 240), (226, 236, 248))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['words'][2][0], g[0]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['words'][2][0]],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[0]['words'][6][0], g[1]['words'][3][0]],
            lambda: [g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[0], 'whoosh')], 3: lambda: [(pp[2], 'whirr')], 4: lambda: [(pp[0], 'beep')], 6: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def wall_cam(d, x, y, t):
    rrect(d, x - 70, y - 40, x + 70, y + 40, r=12, fill=(230, 232, 236), w=6)
    circ(d, x - 70, y, 34, fill=(40, 40, 48), w=6)
    if int(t * 2) % 2: circ(d, x + 40, y - 14, 10, fill=RED, outline=None, w=0)
    line(d, [(x + 40, y - 40), (x + 40, y - 120)], 10, (120, 124, 134))

def police(d, k, t):
    if k <= 0.05: return
    x = 1100 - 420 * k  # cruiser noses in from the right
    rrect(d, x, 1500, x + 400, 1720, r=40, fill=WHITE, w=7)
    d.rectangle([P(x + 6), P(1590), P(x + 394), P(1630)], fill=(30, 50, 120))
    rrect(d, x + 80, 1420, x + 320, 1520, r=30, fill=(30, 34, 44), w=7)
    blink = int(t * 6) % 2
    rrect(d, x + 120, 1384, x + 200, 1424, r=8, fill=RED if blink else (120, 30, 30), w=5)
    rrect(d, x + 200, 1384, x + 280, 1424, r=8, fill=(40, 90, 240) if not blink else (20, 40, 110), w=5)
    for wx in (x + 90, x + 320): circ(d, wx, 1730, 48, fill=(24, 24, 28), w=6)

def podium(d, x, y):
    rrect(d, x - 150, y - 260, x + 150, y, r=10, fill=(140, 96, 60), w=7)
    ctext(d, x, y - 150, 'HOA', 60, WHITE, stroke=4)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        storage(d, 1, t, names_k=1)
        headlights(d, min(1, pop(t, pp[0])))
        c.cast(d, 'mia', 880, 1840, s=1.0, la=-20, ra=-20, look=-1, face='scared' if t > pp[0] else 'flat', t=t)
        if t > pp[0] + 0.6: c.girl(d, 620, 1840, s=1.05, la=-20, ra=-20, look=1, face='smug', t=t, **KAREN)
    elif i == 1:
        storage(d, 1, t, names_k=1)
        headlights(d, 1)
        c.girl(d, 600, 1840, s=1.1, la=-20, ra=60, look=1, face='annoyed', t=t, **KAREN)
        c.cast(d, 'mia', 880, 1840, s=1.0, la=-20, ra=-20, look=-1, face='worried', t=t)
        if t > pp[0]: sign(d, 540, 560, "YOU'RE TRESPASSING", min(1, pop(t, pp[0])), 56, RED, WHITE)
    elif i == 2:
        storage(d, 1, t, names_k=1)
        headlights(d, 1)
        wall_cam(d, 560, 760, t)
        c.girl(d, 600, 1840, s=1.0, la=-20, ra=-20, look=1, face='annoyed', t=t, **KAREN)
        c.cast(d, 'mia', 880, 1840, s=1.0, la=-20, ra=150, look=-1, face='smug', t=t)
        if t > pp[1]: sign(d, 540, 560, 'SMILE :)', min(1, pop(t, pp[1])), 64, YEL, INK)
    elif i == 3:
        storage(d, 1, t, names_k=1)
        wall_cam(d, 560, 760, t)
        police(d, min(1, max(0, (t - pp[1]) / 1.0)), t)
        c.girl(d, 300, 1840, s=1.1, la=-20, ra=-20, look=-1 if t < pp[1] else 1, face='scared' if t > pp[1] else 'worried', t=t, **KAREN)
        if t > pp[2]: sign(d, 540, 560, 'POLICE', min(1, pop(t, pp[2])), 72, (40, 90, 240), WHITE)
    elif i == 4:
        # the haul: a wall of boxes and the count
        for r in range(6):
            for k in range(7):
                box(d, 150 + k * 130, 1840 - r * 140, 0.5 + 0.04 * ((r + k) % 3), label=p2.NAMES[(r * 7 + k) % len(p2.NAMES)])
        if t > pp[0]: sign(d, 540, 520, '211 PACKAGES', min(1, pop(t, pp[0])), 84, RED, WHITE)
        if t > pp[1]: sign(d, 540, 720, '40 NEIGHBORS', min(1, pop(t, pp[1])), 64, YEL, INK)
    elif i == 5:
        # the HOA meeting: hands go up
        sign(d, 540, 520, 'HOA MEETING', 1, 60, (60, 120, 200), WHITE)
        up = t > pp[0]
        for j, (kind, kw) in enumerate(NEIGHBORS):
            x = 160 + j * 250
            if kind == 'girl': c.girl(d, x, 1840, s=0.95, la=-20, ra=150 if up else -20, look=0, face='smile', t=t, **kw)
            else: c.guy(d, x, 1840, s=0.95, la=-20, ra=150 if up else -20, look=0, face='smile', t=t, **kw)
        if pp[0] < t < pp[1]: sign(d, 540, 760, 'KAREN: OUT', min(1, pop(t, pp[0])), 64, RED, WHITE)
        if t > pp[1]: sign(d, 540, 760, 'NEW PRESIDENT: MIA', min(1, pop(t, pp[1])), 56, YEL, INK)
    else:
        c.cast(d, 'mia', 540, 1840, s=1.2, la=-20, ra=150, look=0, face='smile', t=t)
        podium(d, 540, 1850)
        sign(d, 540, 820, 'RULE #1', 1, 64, (60, 120, 200), WHITE)
        if t > pp[0]: sign(d, 540, 1000, 'NO FINES FOR THE TRUTH', min(1, pop(t, pp[0])), 50, YEL, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .9), (3, .95), (4, .9), (5, .4), (5, .95), (6, .95)])
