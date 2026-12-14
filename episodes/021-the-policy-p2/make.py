"""The Policy, Part 2 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../021-the-policy-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
car, handset, DANIEL, CAR = p1.car, p1.handset, p1.DANIEL, p1.CAR

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
MAX_SECONDS = 62  # ~1 min parts (owner); Shorts allow up to 3 min
PART, HOOK, END_CARD, END_Y = 2, ['HIS FIRST WIFE WAS', 'SUPPOSED TO BE DEAD'], 'FOLLOW FOR PART 3', 560
SCENES = [
    [('serious', 'My husband told me his first wife drowned six years ago.'), ('serious', 'A boating accident.'), ('serious', 'He cried when he told me.')],
    [('nervous', "So when she called me on the morning he'd planned my accident, I didn't believe her."),
     ('nervous', 'She told me to meet her at a gas station off Route 9.'), ('nervous', 'I took a cab.')],
    [('mysterious', 'Her name was Claire.'), ('mysterious', 'She looked tired, older than her photos.')],
    [('whispering', '"Six years ago I found a policy too," she said.'), ('whispering', '"One million.'), ('whispering', 'I knew what came next.'),
     ('whispering', 'So I disappeared before he could make me."')],
    [('scared', '"Then who did they bury?"'), ('scared', "She didn't answer that.")],
    [('nervous', 'She slid her phone across the table.'), ('nervous', 'A video, filmed last night, from the end of our street.'),
     ('shocked', 'Daniel, in our driveway, under my car with a flashlight.'), ('shocked', 'Twelve minutes.')],
    [('serious', '"Your brake line is cut," she said.'), ('serious', '"Now you have something real."')],
    [('determined', 'I called the detective.'), ('determined', 'This time, he listened.'), ('determined', 'He told me to go home and act normal.'),
     ('determined', 'Officers would be watching the house.')],
    [('mysterious', "I paid for Claire's coffee."), ('gasps', 'When I turned around to thank her, her chair was empty.')],
    [('nervous', 'That night Daniel made dinner.'), ('nervous', 'He poured me wine.'), ('whispering', 'Then he looked up and said, very softly,'),
     ('whispering', '"Who\'s Claire?"')],
]
ONE = (26, 60, 1054, 1860)
DINER = ('speed', (70, 54, 44), (82, 64, 52))
# one-off: Claire, tired and older than her photos
CLAIRE = dict(skin=(238, 214, 196), hair='long', hair_col=(150, 120, 88), shirt=(140, 146, 156), bottom='pants', bottom_col=(70, 70, 80),
              clip=None, pearls=False, specs=False)
CAB = (240, 196, 50)

def panels(i, t, T):
    if i == 0: return [(ONE, 'mia_room_night', (540, 900))]
    if i == 1: return [(ONE, 'street', (540, 900), (255, 200, 150, 40))]
    if i == 5: return [(ONE, 'speed', (24, 24, 32), (34, 34, 44))]
    if i == 7: return [(ONE, 'street', (540, 900), (255, 200, 150, 40))]
    if i == 9: return [(ONE, 'speed', (40, 26, 24), (52, 34, 30))]
    return [(ONE,) + DINER]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][7][0], g[1]['t0']],
            lambda: [g[1]['words'][9][0], g[2]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[1]['t0'], g[3]['t0']],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[1]['words'][7][0]],
            lambda: [g[1]['t0'], g[3]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {4: lambda: [(pp[0], 'whoosh')], 5: lambda: [(pp[3], 'beep')], 6: lambda: [(pp[0], 'whoosh')], 8: lambda: [(pp[0], 'whoosh')],
            9: lambda: [(pp[1], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def frame_photo(d, x, y, t):
    """A framed photo: his first wife, smiling, on a boat."""
    rrect(d, x - 200, y - 260, x + 200, y + 200, r=8, fill=(120, 86, 56), w=8)
    d.rectangle([P(x - 170), P(y - 230), P(x + 170), P(y + 170)], fill=(150, 200, 236))
    d.rectangle([P(x - 170), P(y + 60), P(x + 170), P(y + 170)], fill=(60, 110, 170))
    c.girl(d, x, y + 150, s=0.42, la=-20, ra=-20, look=0, face='smile', t=0, **CLAIRE)

def table(d, y=1660):
    rrect(d, 60, y, 1020, y + 70, r=10, fill=(150, 64, 56), w=7)
    rrect(d, 480, y + 70, 600, 1860, r=4, fill=(90, 50, 40), w=6) if y + 70 < 1860 else None

def cup(d, x, y):
    rrect(d, x - 40, y - 70, x + 40, y, r=10, fill=WHITE, w=5)
    circ(d, x + 50, y - 36, 20, fill=None, outline=INK, w=5)

def video_phone(d, t, k, legs, beam):
    """Her phone, landscape, playing last night's video: the driveway, legs under the car, a flashlight."""
    if k <= 0.05: return
    w, h = 470 * k, 300 * k
    rrect(d, 540 - w - 30, 1040 - h - 30, 540 + w + 30, 1040 + h + 30, r=40, fill=(24, 24, 28), w=7)
    d.rectangle([P(540 - w), P(1040 - h), P(540 + w), P(1040 + h)], fill=(20, 26, 46))
    d.rectangle([P(540 - w), P(1040 + h * 0.45), P(540 + w), P(1040 + h)], fill=(50, 54, 62))
    car(d, 600, 1040 + h * 0.62, CAR, 0.9 * k)
    gy = 1040 + h * 0.62
    if beam and int(t * 5) % 3:  # flashlight glow spilling out from under the car
        for r, col in ((90, (120, 110, 70)), (55, (200, 190, 120)), (28, (255, 246, 190))): circ(d, 560, gy - 20, r * k, fill=col, outline=None, w=0)
    if legs:  # his legs sticking out from under the car
        for dy in (-14, 14): line(d, [(560 - 120 * k, gy - 20 + dy), (560 - 300 * k, gy - 20 + dy)], 18 * k, (84, 92, 110))
        for dy in (-14, 14): circ(d, 560 - 300 * k, gy - 20 + dy, 14 * k, fill=(30, 30, 34), w=3)
    if int(t * 2) % 2: circ(d, 540 - w + 40, 1040 - h + 40, 12, fill=RED, outline=None, w=0)
    ctext(d, 540 - w + 64, 1040 - h + 40, '11:48 PM', 32, WHITE, anchor='lm', stroke=3)

def wine(d, x, y, full):
    c.poly(d, [(x - 34, y - 140), (x + 34, y - 140), (x + 20, y - 70), (x - 20, y - 70)], (230, 236, 240), 5)
    if full: c.poly(d, [(x - 28, y - 120), (x + 28, y - 120), (x + 20, y - 76), (x - 20, y - 76)], (120, 20, 40), 0)
    line(d, [(x, y - 70), (x, y - 10)], 7, (230, 236, 240)); line(d, [(x - 30, y - 8), (x + 30, y - 8)], 7, (230, 236, 240))

def candle(d, x, y, t):
    rrect(d, x - 16, y - 120, x + 16, y, r=4, fill=(250, 240, 220), w=4)
    circ(d, x + math.sin(t * 9) * 3, y - 140, 14, fill=(255, 200, 60), w=3)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        frame_photo(d, 720, 1100, t)
        c.cast(d, 'mia', 250, 1840, s=1.1, la=-20, ra=-20, look=1, face='flat', t=t)
        if t > pp[0]: sign(d, 720, 700, 'DROWNED. 6 YEARS AGO.', min(1, pop(t, pp[0])), 46, INK, WHITE)
    elif i == 1:
        x = 1100 - 400 * min(1, max(0, (t - pp[1]) / 0.8))
        car(d, x, 1780, CAB, 1.0)
        c.cast(d, 'mia', 200, 1840, s=1.1, la=-20, ra=-20, look=1, face='worried', t=t)
        if t > pp[0]: sign(d, 600, 640, 'GAS STATION, ROUTE 9', min(1, pop(t, pp[0])), 48, YEL, INK)
    elif i == 2:
        # the booth: Claire across the table
        c.girl(d, 700, 1840, s=1.15, la=-20, ra=-20, look=-1, face='flat', t=t, **CLAIRE)
        c.cast(d, 'mia', 250, 1840, s=1.1, la=-20, ra=-20, look=1, face='worried', t=t)
        table(d); cup(d, 860, 1660)
        if t > pp[0]: sign(d, 700, 760, 'CLAIRE', min(1, pop(t, pp[0])), 72, INK, WHITE)
    elif i == 3:
        c.girl(d, 540, 1840, s=1.5, la=-20, ra=-20, look=0, face='flat', t=t, **CLAIRE)
        table(d, 1700)
        if t > pp[0]: sign(d, 540, 640, 'POLICY: $1,000,000', min(1, pop(t, pp[0])), 54, RED, WHITE)
        if t > pp[1]: sign(d, 540, 820, 'SO I DISAPPEARED', min(1, pop(t, pp[1])), 54, YEL, INK)
    elif i == 4:
        c.cast(d, 'mia', 540, 1840, s=1.5, la=-20, ra=-20, look=0, face='scared', t=t)
        table(d, 1700)
        if t > pp[0]: sign(d, 540, 700, 'WHO DID THEY BURY?', min(1, pop(t, pp[0])), 60, RED, WHITE)
        if t > pp[1]: sign(d, 540, 880, '...', min(1, pop(t, pp[1])), 72, INK, WHITE)
    elif i == 5:
        video_phone(d, t, min(1, pop(t, pp[0], 0.4)), legs=t > pp[2], beam=t > pp[2])
        if t > pp[1]: sign(d, 540, 560 + 80, 'LAST NIGHT. OUR STREET.', min(1, pop(t, pp[1])), 44, INK, WHITE)
        if t > pp[3]: sign(d, 540, 1560, '12 MINUTES', min(1, pop(t, pp[3])), 66, RED, WHITE)
    elif i == 6:
        c.girl(d, 700, 1840, s=1.15, la=-20, ra=60, look=-1, face='flat', t=t, **CLAIRE)
        c.cast(d, 'mia', 250, 1840, s=1.1, la=-20, ra=-20, look=1, face='o', t=t)
        table(d); cup(d, 860, 1660)
        if t > pp[0]: sign(d, 540, 700, 'BRAKE LINE: CUT', min(1, pop(t, pp[0])), 64, RED, WHITE)
        if t > pp[1]: sign(d, 540, 880, 'SOMETHING REAL', min(1, pop(t, pp[1])), 54, YEL, INK)
    elif i == 7:
        p = c.cast(d, 'mia', 380, 1840, s=1.2, la=-20, ra=150, look=1, face='flat', t=t)
        handset(d, p['rh'][0], p['rh'][1] - 30, 1.1)
        if t > pp[0]: sign(d, 600, 640, 'DETECTIVE: LISTENING', min(1, pop(t, pp[0])), 46, (40, 44, 60), WHITE)
        if t > pp[1]: sign(d, 600, 820, 'GO HOME. ACT NORMAL.', min(1, pop(t, pp[1])), 50, YEL, INK)
        if t > pp[2]: sign(d, 600, 1000, 'OFFICERS WATCHING', min(1, pop(t, pp[2])), 46, (40, 90, 200), WHITE)
    elif i == 8:
        gone = t > pp[0]
        if not gone: c.girl(d, 700, 1840, s=1.15, la=-20, ra=-20, look=-1, face='flat', t=t, **CLAIRE)
        else: rrect(d, 590, 1260, 810, 1660, r=20, fill=(120, 50, 44), w=7)  # the empty booth seat
        c.cast(d, 'mia', 250, 1840, s=1.1, la=-20, ra=60, look=1, face='o' if gone else 'smile', t=t)
        table(d); cup(d, 860, 1660); cup(d, 420, 1660)
        if gone: sign(d, 700, 900, 'EMPTY', min(1, pop(t, pp[0])), 72, RED, WHITE)
    else:
        # dinner: candle, wine, his soft voice
        c.guy(d, 760, 1840, s=1.15, la=-20, ra=-20, look=-1, face='smile' if t < pp[1] else 'flat', t=t, **DANIEL)
        c.cast(d, 'mia', 260, 1840, s=1.1, la=-20, ra=-20, look=1, face='worried' if t < pp[1] else 'scared', t=t)
        table(d)
        candle(d, 540, 1660, t); wine(d, 420, 1660, t > pp[0]); wine(d, 900, 1660, True)
        if t > pp[1]: sign(d, 540, 820, '"WHO\'S CLAIRE?"', min(1, pop(t, pp[1])), 72, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .9), (3, .9), (4, .9), (5, .5), (5, .95), (6, .9), (7, .95), (8, .9), (9, .9), (9, .99)])
