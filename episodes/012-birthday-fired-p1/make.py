"""My Boss Fired Me on My Birthday, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 1, ['FIRED ON MY', 'BIRTHDAY'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('sad', 'It was my birthday.'), ('sad', 'The office even got me a cake.')],
    [('nervous', 'Then my boss, Mr. Grant,'), ('nervous', 'called me into his office'), ('nervous', 'in front of everyone.')],
    [('angry', 'He said my app idea was worthless,'), ('angry', 'that I was worthless,'), ('angry', 'and that I was fired.')],
    [('frustrated', 'He kept my laptop.'), ('frustrated', 'He said it was company property.')],
    [('sad', 'I walked out holding a birthday cake and a cardboard box.')],
    [('mysterious', 'But on my way out,'), ('mysterious', 'the receptionist grabbed my arm and whispered,')],
    [('mysterious', '"Check your contract.'), ('mysterious', 'Page nine."')],
]
ONE = (26, 60, 1054, 1860)
GRANT = dict(skin=(214, 170, 130), hair='swept', hair_col=(30, 28, 30), shirt=(40, 52, 86), pants=(40, 44, 56), mustache=True)  # one-off: the boss
RECEP = dict(skin=(120, 78, 52), hair='ponytail', hair_col=(196, 70, 40), shirt=(250, 200, 60), bottom='pants', bottom_col=(54, 58, 70),
             clip=None, pearls=False, specs=True)  # one-off: the receptionist
CW1 = dict(skin=(232, 190, 160), hair='curly', hair_col=(40, 30, 26), shirt=(150, 100, 170), bottom='skirt', bottom_col=(70, 70, 80), clip=None, pearls=False)
CW2 = dict(skin=(176, 120, 84), hair='buzz', hair_col=(30, 24, 22), shirt=(70, 150, 120), top='tee')

def panels(i, t, T):
    if i in (0, 1, 2, 3, 4): return [(ONE, 'office', (540, 900))]
    return [(ONE, 'speed', (230, 220, 200), (240, 232, 214))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][3][0], g[1]['words'][6][0]],
            lambda: [g[0]['words'][4][0], g[2]['t0']],
            lambda: [g[0]['words'][6][0], g[2]['words'][4][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][9][0]],
            lambda: [g[1]['words'][2][0]],
            lambda: [g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'whoosh')], 6: lambda: [(pp[0], 'beep')]}.get(i, list)()

# ---------- props ----------
def cake(d, x, y, s=1.0, lit=True, t=0):
    rrect(d, x - 120 * s, y - 110 * s, x + 120 * s, y, r=14, fill=(250, 236, 220), w=7)
    line(d, [(x - 116 * s, y - 70 * s), (x + 116 * s, y - 70 * s)], 12 * s, (240, 130, 170))
    for k in (-60, 0, 60):
        rrect(d, x + k * s - 8 * s, y - 170 * s, x + k * s + 8 * s, y - 110 * s, r=3, fill=(120, 180, 240), w=4)
        if lit: circ(d, x + k * s, y - 186 * s + math.sin(t * 9 + k) * 3, 12 * s, fill=(255, 200, 60), w=3)

def party_hat(d, hx, hy, s=1.0):
    c.poly(d, [(hx - 40 * s, hy), (hx + 40 * s, hy), (hx + 6 * s, hy - 110 * s)], (90, 170, 240), 5)
    circ(d, hx + 6 * s, hy - 116 * s, 14 * s, fill=YEL, w=4)

def laptop(d, x, y, s=1.0):
    rrect(d, x - 110 * s, y - 150 * s, x + 110 * s, y, r=8, fill=(60, 64, 72), w=7)
    rrect(d, x - 96 * s, y - 136 * s, x + 96 * s, y - 14 * s, r=4, fill=(120, 190, 240), w=0, outline=None)

def cardbox(d, x, y, s=1.0):
    rrect(d, x - 130 * s, y - 120 * s, x + 130 * s, y, r=6, fill=(196, 150, 96), w=7)
    line(d, [(x - 100 * s, y - 120 * s), (x - 60 * s, y - 170 * s)], 10, (60, 120, 80))  # a plant poking out

def head_of(p): return (p['head'][0], p['head'][1]) if 'head' in p else None

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # his desk, a party hat, a cake with candles
        p = c.cast(d, 'hale', 380, 1740, s=1.2, la=-20, ra=-20, look=1, face='smile', t=t)
        party_hat(d, 380, 1740 - 470 * 1.2 + 10)
        rrect(d, 560, 1520, 1000, 1580, r=6, fill=(150, 104, 70), w=7)
        if t > pp[1]: cake(d, 780, 1520, 1.0, t=t)
        if t > pp[0]: sign(d, 540, 760, 'HAPPY BIRTHDAY!', min(1, pop(t, pp[0])), 54, (240, 130, 170), WHITE)
    elif i == 1:
        # Mr. Grant points at him across the office; coworkers turn to look
        c.girl(d, 160, 1500, s=0.75, la=-20, ra=-20, look=1, face='o' if t > pp[1] else 'smile', t=t, **CW1)
        c.guy(d, 920, 1500, s=0.75, la=-20, ra=-20, look=-1, face='o' if t > pp[1] else 'smile', t=t, **CW2)
        c.guy(d, 720, 1780, s=1.2, la=-20, ra=60 if t > pp[0] else -20, look=-1, face='flat', t=t, **GRANT)
        c.cast(d, 'hale', 300, 1780, s=1.15, la=-20, ra=-20, look=1, face='worried', t=t)
        if t > pp[0]: sign(d, 720, 760, 'MR. GRANT', min(1, pop(t, pp[0])), 54, (40, 52, 86), WHITE)
    elif i == 2:
        # Grant, close and loud: WORTHLESS... FIRED!
        c.guy(d, 620, 1850, s=1.6, la=-20, ra=-60, look=-1, face='annoyed', t=t, **GRANT)
        c.cast(d, 'hale', 180, 1850, s=1.0, la=-20, ra=-20, look=1, face='worried', t=t)
        if t > pp[0]: sign(d, 540, 640, 'WORTHLESS', min(1, pop(t, pp[0])), 60, INK, YEL)
        if t > pp[1]: starburst(d, 300, 900, min(1, pop(t, pp[1])) * 0.85, 'FIRED!')
    elif i == 3:
        # Grant keeps his laptop: COMPANY PROPERTY
        p = c.guy(d, 680, 1780, s=1.2, la=-20, ra=60, look=-1, face='smug', t=t, **GRANT)
        if t > pp[0] - 0.4: laptop(d, p['rh'][0] + 60, p['rh'][1] + 40)
        c.cast(d, 'hale', 280, 1780, s=1.15, la=-20, ra=60, look=1, face='worried', t=t)
        if t > pp[1]: sign(d, 540, 760, 'COMPANY PROPERTY', min(1, pop(t, pp[1])), 50, RED, WHITE)
    elif i == 4:
        # the walk of shame: box in his arms, cake on top, hat still on
        k = min(1, t / max(0.5, T['dur']))
        x = 260 + 300 * k
        sw = math.sin(t * 8) * 10
        c.cast(d, 'hale', x, 1760, s=1.15, la=-60, ra=-60, ll=-6 + sw, rl=6 - sw, look=1, face='worried', t=t)
        party_hat(d, x, 1760 - 470 * 1.15 + 10, 0.95)
        cardbox(d, x, 1650, 0.9)  # held at the waist so the cake on top stays below his face
        if t > pp[0]: cake(d, x, 1542, 0.42, lit=False)
    elif i == 5:
        # the receptionist catches his arm
        c.girl(d, 700, 1780, s=1.2, la=-20, ra=-60, look=-1, face='worried', t=t, **RECEP)
        c.cast(d, 'hale', 300, 1780, s=1.15, la=-20, ra=60, look=1, face='o' if t > pp[0] else 'worried', t=t)
        if t > pp[0]: sign(d, 540, 760, 'PSST...', min(1, pop(t, pp[0])), 56, YEL, INK)
    else:
        # close: she whispers it
        c.girl(d, 540, 1850, s=1.9, la=-20, ra=-130, look=0, face='flat', t=t, **RECEP)
        if t > pp[0]: starburst(d, 540, 600, min(1, pop(t, pp[0])) * 0.9, 'PAGE 9')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .5), (2, .95), (3, .9), (4, .9), (5, .9), (6, .5), (6, .97)])
