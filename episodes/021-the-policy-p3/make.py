"""The Policy, Part 3 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(n, d):
    s = importlib.util.spec_from_file_location(n, HERE + '/../' + d + '/make.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
p1, p2, hoa = _load('p1', '021-the-policy-p1'), _load('p2', '021-the-policy-p2'), _load('hoa', '011-porch-thief-p3')
DANIEL, DET, CLAIRE = p1.DANIEL, p1.DET, p2.CLAIRE
table, cup, wine, candle, police = p2.table, p2.cup, p2.wine, p2.candle, hoa.police

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
MAX_SECONDS = 62  # ~1 min parts (owner); Shorts allow up to 3 min
PART, HOOK, END_CARD, END_Y = 3, ['THE POLICE GOT HIM.', 'THEN THEY CALLED ME.'], 'WHO WAS CLAIRE?', 560
SCENES = [
    [('serious', 'My husband planned to kill me in a car accident.'), ('serious', 'His first wife, the one he said drowned, warned me just in time.'),
     ('scared', 'And now he was asking me her name across the dinner table.')],
    [('scared', "I didn't answer."), ('scared', "I didn't have to."), ('gasps', 'The front door burst open.'), ('gasps', 'Officers.'), ('gasps', 'Guns drawn.')],
    [('nervous', "Daniel didn't fight."), ('nervous', 'He just kept staring at me.'), ('nervous', 'In the cruiser, he said one thing through the window:'),
     ('whispering', '"I never cut those brakes."')],
    [('serious', 'They found the cut line.'), ('serious', 'They found the forged policy.'), ('serious', 'They found his search history.'),
     ('serious', "He'll never see daylight again.")],
    [('nervous', 'Three days later, the detective called me into the station.'), ('nervous', "He wasn't smiling.")],
    [('serious', '"Mia.'), ('serious', 'Six years ago, the body from that boating accident was identified by dental records.'), ('serious', 'It was Claire.'),
     ('serious', 'She\'s been dead the whole time."')],
    [('scared', 'I told him that was impossible.'), ('scared', 'I sat across from her.'), ('scared', 'I bought her coffee.')],
    [('shocked', 'He turned his screen toward me.'), ('shocked', 'Gas station footage.'), ('shocked', 'My table.'), ('whispering', "I'm sitting alone."),
     ('whispering', 'Talking to an empty chair.')],
    [('mysterious', 'That night, a letter came.'), ('mysterious', 'No stamp.'), ('mysterious', "My name in handwriting I'd seen once before."),
     ('mysterious', 'At the bottom of a policy.')],
    [('whispering', 'It said, "We\'re even now."')],
]
ONE = (26, 60, 1054, 1860)
NIGHT = (10, 14, 40, 120)

def panels(i, t, T):
    if i in (0, 1): return [(ONE, 'speed', (40, 26, 24), (52, 34, 30))]
    if i == 2: return [(ONE, 'street', (540, 900))]
    if i in (4, 5): return [(ONE, 'office', (540, 900))]
    if i == 6: return [(ONE, 'office', (540, 900), (20, 20, 40, 110))]
    if i in (8, 9): return [(ONE, 'mia_room_night', (540, 900))]
    return [(ONE, 'speed', (30, 32, 40), (40, 42, 52))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[2]['t0']],
            lambda: [g[2]['t0'], g[4]['t0']],
            lambda: [g[2]['t0'], g[3]['t0']],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[1]['t0']],
            lambda: [g[1]['words'][10][0], g[2]['t0'], g[3]['t0']],
            lambda: [g[0]['words'][4][0], g[2]['t0']],
            lambda: [g[1]['t0'], g[3]['t0'], g[4]['t0']],
            lambda: [g[0]['words'][2][0], g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'whoosh')], 3: lambda: [(p, 'beep') for p in pp[:3]], 5: lambda: [(pp[1], 'whoosh')],
            7: lambda: [(pp[1], 'whoosh')], 9: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def strobe(d, t, k):
    """Red and blue light washing the room from the doorway."""
    if k <= 0.05: return
    col = (200, 40, 50) if int(t * 6) % 2 else (40, 80, 220)
    for e in range(4): rrect(d, 26 + e * 14, 60 + e * 14, 1054 - e * 14, 1860 - e * 14, r=10, fill=None, outline=col, w=14)

def card(d, x, y, title, body, k, col=RED):
    if k <= 0.05: return
    w, h = 420 * k, 120 * k
    rrect(d, x - w, y - h, x + w, y + h, r=12, fill=(250, 248, 240), w=7)
    ctext(d, x, y - 50 * k, title, int(36 * k), (90, 90, 100))
    ctext(d, x, y + 30 * k, body, int(46 * k), col)

def scrawl(d, x, y, w, k, col=(30, 50, 140)):
    """The same stiff hand as the forged signature."""
    pts = [(x - w / 2 + j * w / 19, y + 22 * k * math.sin(j * 1.3)) for j in range(20)]
    line(d, pts, 7, col)

def monitor(d, t, k):
    """Gas-station CCTV: the booth from above; Mia, talking; the seat opposite, empty."""
    if k <= 0.05: return
    w, h = 460 * k, 330 * k
    rrect(d, 540 - w - 30, 1080 - h - 30, 540 + w + 30, 1080 + h + 30, r=16, fill=(40, 40, 46), w=7)
    d.rectangle([P(540 - w), P(1080 - h), P(540 + w), P(1080 + h)], fill=(70, 80, 76))
    rrect(d, 540 - 300 * k, 1080 - 60 * k, 540 + 300 * k, 1080 + 60 * k, r=8, fill=(130, 70, 60), w=5)  # table
    rrect(d, 540 + 140 * k, 1080 - 250 * k, 540 + 320 * k, 1080 - 90 * k, r=14, fill=(110, 56, 48), w=5)  # her seat: empty
    c.cast(d, 'mia', 540 - 200 * k, 1080 + 300 * k, s=0.42 * k, la=-20, ra=60 if int(t * 3) % 2 else 20, look=1, face='smile', t=t)
    cup(d, 540 - 120 * k, 1080 + 10 * k); cup(d, 540 + 230 * k, 1080 + 10 * k)
    ctext(d, 540 - w + 30, 1080 - h + 34, 'CAM 2  09:14 AM', 30, WHITE, anchor='lm', stroke=3)
    if int(t * 2) % 2: circ(d, 540 + w - 40, 1080 - h + 34, 12, fill=RED, outline=None, w=0)

def envelope(d, k):
    if k <= 0.05: return
    w, h = 380 * k, 240 * k
    rrect(d, 540 - w, 1100 - h, 540 + w, 1100 + h, r=8, fill=(244, 236, 216), w=7)
    line(d, [(540 - w, 1100 - h), (540, 1100), (540 + w, 1100 - h)], 6, (180, 170, 150))
    rrect(d, 540 + w - 120 * k, 1100 - h + 30 * k, 540 + w - 30 * k, 1100 - h + 140 * k, r=4, fill=None, outline=(190, 180, 160), w=4)  # no stamp
    scrawl(d, 540, 1100 + 120 * k, 300 * k, k)

def letter(d, k):
    if k <= 0.05: return
    w, h = 400 * k, 440 * k
    rrect(d, 540 - w, 1200 - h, 540 + w, 1200 + h, r=8, fill=(248, 244, 232), w=7)
    ctext(d, 540, 1200, "WE'RE EVEN NOW.", int(70 * k), (30, 50, 140))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        c.guy(d, 760, 1840, s=1.15, la=-20, ra=-20, look=-1, face='flat', t=t, **DANIEL)
        c.cast(d, 'mia', 260, 1840, s=1.1, la=-20, ra=-20, look=1, face='scared', t=t)
        table(d); candle(d, 540, 1660, t); wine(d, 420, 1660, True); wine(d, 900, 1660, True)
        if t > pp[0]: sign(d, 540, 760, '"WHO\'S CLAIRE?"', min(1, pop(t, pp[0])), 64, RED, WHITE)
    elif i == 1:
        burst = t > pp[0]
        c.guy(d, 760, 1840, s=1.15, la=-20, ra=-20, look=-1 if not burst else 1, face='flat' if not burst else 'o', t=t, **DANIEL)
        c.cast(d, 'mia', 260, 1840, s=1.1, la=-20, ra=-20, look=1, face='scared', t=t)
        table(d); candle(d, 540, 1660, t); wine(d, 420, 1660, True); wine(d, 900, 1660, True)
        strobe(d, t, 1 if burst else 0)
        if burst: starburst(d, 540, 860, min(1, pop(t, pp[0])) * 1.2, 'POLICE!')
    elif i == 2:
        police(d, 1, t)
        c.guy(d, 520, 1840, s=1.1, la=-20, ra=-20, look=-1, face='flat', t=t, **DANIEL)
        c.cast(d, 'mia', 160, 1840, s=1.0, la=-20, ra=-20, look=1, face='worried', t=t)
        if t > pp[1]: sign(d, 540, 760, '"I NEVER CUT THOSE BRAKES."', min(1, pop(t, pp[1])), 46, INK, WHITE)
    elif i == 3:
        card(d, 540, 700, 'EVIDENCE #1', 'BRAKE LINE: CUT', min(1, pop(t, pp[0])) if t > pp[0] else 0)
        card(d, 540, 1000, 'EVIDENCE #2', 'FORGED POLICY', min(1, pop(t, pp[1])) if t > pp[1] else 0)
        card(d, 540, 1300, 'EVIDENCE #3', 'SEARCH HISTORY', min(1, pop(t, pp[2])) if t > pp[2] else 0)
        if t > pp[3]: sign(d, 540, 1600, 'LIFE. NO PAROLE.', min(1, pop(t, pp[3])), 66, RED, WHITE)
    elif i == 4:
        c.guy(d, 760, 1840, s=1.1, la=-20, ra=-20, look=-1, face='flat', t=t, **DET)
        c.cast(d, 'mia', 260, 1840, s=1.1, la=-20, ra=-20, look=1, face='smile' if t < pp[0] else 'worried', t=t)
        sign(d, 540, 640, '3 DAYS LATER', 1, 52, (40, 44, 60), WHITE)
    elif i == 5:
        c.guy(d, 540, 1840, s=1.5, la=-20, ra=-20, look=0, face='flat', t=t, **DET)
        if t > pp[0]: sign(d, 540, 640, 'DENTAL RECORDS: CLAIRE', min(1, pop(t, pp[0])), 48, INK, WHITE)
        if t > pp[2]: sign(d, 540, 820, 'DEAD 6 YEARS', min(1, pop(t, pp[2])), 72, RED, WHITE)
    elif i == 6:
        c.cast(d, 'mia', 540, 1840, s=1.5, la=-20, ra=-20, look=0, face='scared', t=t)
        if t > pp[0]: sign(d, 540, 640, 'IMPOSSIBLE', min(1, pop(t, pp[0])), 72, INK, WHITE)
        if t > pp[1]: sign(d, 540, 820, 'I BOUGHT HER COFFEE', min(1, pop(t, pp[1])), 52, YEL, INK)
    elif i == 7:
        monitor(d, t, min(1, pop(t, 0.1, 0.4)))
        if t > pp[1]: sign(d, 540, 600, 'ALONE', min(1, pop(t, pp[1])), 80, RED, WHITE)
        if t > pp[2]: sign(d, 540, 1560, 'TALKING TO AN EMPTY CHAIR', min(1, pop(t, pp[2])), 44, INK, WHITE)
    elif i == 8:
        envelope(d, min(1, pop(t, pp[0], 0.4)) if t > pp[0] - 0.3 else 0)
        if t > pp[1]: sign(d, 540, 700, 'NO STAMP', min(1, pop(t, pp[1])), 60, INK, WHITE)
        if t > pp[2]: sign(d, 540, 1560, 'THE SAME HANDWRITING', min(1, pop(t, pp[2])), 52, RED, WHITE)
    else:
        letter(d, min(1, pop(t, pp[0], 0.5)) if t > pp[0] - 0.4 else 0)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .95), (3, .95), (4, .9), (5, .95), (6, .9), (7, .95), (8, .95), (9, .5), (9, .99)])
