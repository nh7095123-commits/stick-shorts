"""My Boss Fired Me on My Birthday, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(n, d):
    s = importlib.util.spec_from_file_location(n, HERE + '/../' + d + '/make.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
p1, p2 = _load('p1', '012-birthday-fired-p1'), _load('p2', '012-birthday-fired-p2')
cake, party_hat, GRANT, SUIT, pitch_screen = p1.cake, p1.party_hat, p1.GRANT, p2.SUIT, p2.pitch_screen

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 3, ['HE WAS PITCHING', 'MY APP'], 'WORTH THE WAIT?', 560
SCENES = [
    [('angry', 'My old boss was pitching my app to investors as his own.'), ('determined', 'And I just walked into the room.')],
    [('nervous', 'Grant froze.'), ('nervous', 'Then he laughed and said, "Security will walk him out."')],
    [('curious', 'But the lead investor raised her hand and said, "Let\'s see the live demo first."')],
    [('smug', 'Grant opened my laptop.'), ('smug', 'It asked for the admin password.'), ('smug', "He didn't have it.")],
    [('smug', 'I walked over and typed it in.'), ('smug', 'The screen lit up:'), ('smug', 'Built by Hale.')],
    [('happy', "They didn't fund Grant."), ('happy', 'They funded me.')],
    [('smug', 'One year later, my company bought his building.'), ('smug', 'Last week, Grant applied for a job.'), ('smug', 'I said no.')],
    [('happy', 'Happy birthday to me.')],
]
ONE = (26, 60, 1054, 1860)
DIM = (20, 30, 60, 70)
# one-off: the lead investor
INVESTOR = dict(skin=(200, 150, 110), hair='long', hair_col=(20, 20, 24), shirt=(150, 30, 60), bottom='pants', bottom_col=(30, 30, 40),
                clip=None, pearls=True, specs=False)

def panels(i, t, T):
    if i in (3, 4): return [(ONE, 'speed', (30, 32, 44), (40, 42, 56))]
    if i == 6: return [(ONE, 'street', (540, 900))]
    if i == 7: return [(ONE, 'speed', (240, 200, 214), (250, 214, 226))]
    return [(ONE, 'office', (540, 900), DIM)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']],
            lambda: [g[1]['words'][5][0]],
            lambda: [g[0]['words'][5][0], g[0]['words'][10][0]],
            lambda: [g[1]['words'][4][0], g[2]['t0']],
            lambda: [g[0]['words'][4][0], g[2]['t0']],
            lambda: [g[1]['t0']],
            lambda: [g[0]['words'][5][0], g[1]['words'][4][0], g[2]['words'][2][0]],
            lambda: [g[0]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {3: lambda: [(pp[1], 'beep')], 4: lambda: [(pp[1], 'whirr')], 5: lambda: [(pp[0], 'whoosh')], 7: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def big_laptop(d, state, t, dots=0):
    """state: 'login' (password box), 'denied', or 'built' (BUILT BY HALE)."""
    rrect(d, 160, 520, 920, 1080, r=16, fill=(60, 64, 72), w=8)
    bg = (240, 246, 255) if state == 'built' else (40, 44, 56)
    d.rectangle([P(190), P(550), P(890), P(1050)], fill=bg)
    c.poly(d, [(110, 1080), (970, 1080), (1020, 1150), (60, 1150)], (90, 94, 104), 7)
    if state == 'built':
        rrect(d, 440, 600, 640, 800, r=40, fill=(90, 170, 240), w=6)
        ctext(d, 540, 700, 'APP', 54, WHITE, stroke=4)
        ctext(d, 540, 900, 'BUILT BY HALE', 70, INK)
    else:
        ctext(d, 540, 660, 'ADMIN PASSWORD', 48, WHITE)
        rrect(d, 290, 740, 790, 840, r=10, fill=WHITE, w=5)
        ctext(d, 320, 790, '*' * dots, 60, INK, anchor='lm')
        if state == 'denied': ctext(d, 540, 950, 'ACCESS DENIED', 56, RED)

def building(d, k):
    rrect(d, 240, 700, 840, 1760, r=6, fill=(170, 176, 190), w=8)
    for r in range(6):
        for q in range(4): rrect(d, 290 + q * 140, 760 + r * 140, 380 + q * 140, 850 + r * 140, r=4, fill=(120, 180, 230), w=4)
    if k > 0.05:
        rrect(d, 300 - 40 * (1 - k), 640, 780 + 40 * (1 - k), 740, r=10, fill=(60, 120, 200), w=6)
        ctext(d, 540, 690, 'HALE APPS', int(56 * k), WHITE, stroke=4)

def resume(d, x, y, k):
    if k <= 0.05: return
    rrect(d, x - 130 * k, y - 170 * k, x + 130 * k, y + 170 * k, r=6, fill=WHITE, w=6)
    ctext(d, x, y - 120 * k, 'RESUME', int(40 * k), INK)
    ctext(d, x, y - 60 * k, 'GRANT', int(34 * k), (80, 80, 90))
    for r in range(4): line(d, [(x - 90 * k, y + (r * 40) * k), (x + 90 * k, y + (r * 40) * k)], 8 * k, (190, 190, 200))
    if k >= 1: line(d, [(x - 110, y + 150), (x + 110, y - 150)], 16, RED)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        pitch_screen(d, t)
        c.guy(d, 800, 1840, s=1.0, la=-20, ra=150, look=-1, face='smug', t=t, **GRANT)
        walk = min(1, max(0, (t - pp[0]) / 1.0))
        if t > pp[0] - 0.2: c.cast(d, 'hale', 120 + 260 * walk, 1840, s=1.1, la=-20, ra=-20, look=1, face='flat', t=t, shirt=SUIT)
    elif i == 1:
        pitch_screen(d, t)
        laugh = t > pp[0]
        c.guy(d, 760, 1840, s=1.05, la=-20, ra=60 if laugh else -20, look=-1, face='big' if laugh else 'scared', t=t, **GRANT)
        c.cast(d, 'hale', 330, 1840, s=1.1, la=-20, ra=-20, look=1, face='flat', t=t, shirt=SUIT)
        if laugh: sign(d, 540, 1300, 'SECURITY!', min(1, pop(t, pp[0])), 64, RED, WHITE)
    elif i == 2:
        # the lead investor, seated at the table, raises her hand
        rrect(d, 60, 1560, 1020, 1640, r=10, fill=(120, 84, 56), w=7)
        c.girl(d, 540, 1840, s=1.2, la=-20, ra=150 if t > pp[0] else -20, look=0, face='flat', t=t, **INVESTOR)
        rrect(d, 60, 1560, 1020, 1640, r=10, fill=(120, 84, 56), w=7)
        sign(d, 540, 560, 'LEAD INVESTOR', 1, 48, (60, 120, 200), WHITE)
        if t > pp[1]: sign(d, 540, 800, 'LIVE DEMO, PLEASE', min(1, pop(t, pp[1])), 56, YEL, INK)
    elif i == 3:
        big_laptop(d, 'denied' if t > pp[1] else 'login', t, dots=min(6, int(max(0, t - pp[0]) * 5)))
        c.guy(d, 540, 1850, s=1.0, la=-20, ra=-20, look=0, face='worried' if t < pp[1] else 'scared', t=t, **GRANT)
    elif i == 4:
        built = t > pp[1]
        big_laptop(d, 'built' if built else 'login', t, dots=min(10, int(max(0, t - pp[0]) * 6)))
        c.cast(d, 'hale', 540, 1850, s=1.0, la=-20, ra=-20, look=0, face='smug' if built else 'flat', t=t, shirt=SUIT)
    elif i == 5:
        c.girl(d, 330, 1840, s=1.1, la=-20, ra=60, look=1, face='smile', t=t, **INVESTOR)
        c.cast(d, 'hale', 760, 1840, s=1.1, la=-60, ra=-20, look=-1, face='smile', t=t, shirt=SUIT)
        if t < pp[0]: sign(d, 540, 640, 'NOT GRANT', min(1, pop(t, 0.3)), 64, RED, WHITE)
        else: sign(d, 540, 640, 'FUNDED', min(1, pop(t, pp[0])), 84, (60, 170, 90), WHITE)
    elif i == 6:
        building(d, min(1, pop(t, pp[0])) if t > pp[0] else 0)
        if t > pp[1]: resume(d, 840, 1500, min(1, pop(t, pp[1])) if t < pp[2] else 1)
        if t > pp[2]: sign(d, 540, 1200, 'NO.', min(1, pop(t, pp[2])), 90, RED, WHITE)
        c.cast(d, 'hale', 230, 1850, s=0.95, la=-20, ra=-20, look=1, face='smug', t=t, shirt=SUIT)
    else:
        p = c.cast(d, 'hale', 360, 1850, s=1.2, la=-20, ra=60, look=1, face='smile', t=t, shirt=SUIT)
        if 'head' in p: party_hat(d, p['head'][0], p['head'][1] - 70, 1.0)
        rrect(d, 600, 1600, 1000, 1660, r=8, fill=(120, 84, 56), w=7)
        cake(d, 800, 1600, 0.9, t=t)
        if t > pp[0]: sign(d, 540, 820, 'HAPPY BIRTHDAY TO ME', min(1, pop(t, pp[0])), 56, YEL, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .9), (3, .95), (4, .95), (5, .95), (6, .97), (7, .6)])
