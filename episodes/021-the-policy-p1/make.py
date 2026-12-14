"""The Policy, Part 1 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
MAX_SECONDS = 62  # ~1 min parts (owner)
PART, HOOK, END_CARD, END_Y = 1, ['I HEARD MY HUSBAND', 'PLAN MY DEATH'], 'FOLLOW FOR PART 2', 560
SCENES = [
    [('serious', 'I came home early on a Tuesday.'), ('serious', "My husband's truck was in the driveway, and I could hear him in the garage, on the phone.")],
    [('whispering', '"Friday," he said.'), ('whispering', '"It has to look like an accident."')],
    [('scared', 'I stood in the hallway until he hung up.'), ('scared', 'Then I walked back out to my car and pretended to pull in for the first time.')],
    [('nervous', 'That night, while he slept, I opened the filing cabinet in his office.')],
    [('shocked', 'A life insurance policy.'), ('shocked', 'Two million dollars.'), ('shocked', 'On me.')],
    [('serious', 'The signature at the bottom was my name.'), ('serious', "It wasn't my handwriting.")],
    [('frustrated', 'The next morning I went to the police.'), ('frustrated', 'A detective listened, then shook his head.'),
     ('frustrated', '"A phone call isn\'t a crime, ma\'am.'), ('frustrated', 'Bring me something real."')],
    [('determined', 'So I packed a bag and hid it in the trunk.'), ('determined', "Thursday night, I'd leave."),
     ('scared', "Thursday night, my car wouldn't start.")],
    [('scared', 'My phone had disappeared from my nightstand.')],
    [('nervous', 'Friday morning, Daniel kissed my forehead and put my keys in my hand.'), ('nervous', '"Got the car fixed for you, babe.'), ('nervous', 'Brakes too."')],
    [('scared', 'I stood in the driveway, holding the keys.'), ('gasps', 'Then the old landline in the kitchen rang.')],
    [('whispering', "A woman's voice."), ('whispering', 'Calm.'), ('whispering', '"Don\'t get in that car, Mia.'), ('whispering', 'I was his first wife."')],
]
ONE = (26, 60, 1054, 1860)
NIGHT = (10, 14, 40, 120)
# one-off cast for this story
DANIEL = dict(skin=(232, 196, 166), hair='curly', hair_col=(96, 64, 40), shirt=(110, 130, 104), top='shirt', pants=(54, 60, 74))
DET = dict(skin=(150, 104, 74), hair='bald', hair_col=(40, 40, 40), shirt=(214, 212, 200), top='shirt', pants=(50, 54, 66), mustache=True)
CAR, TRUCK = (150, 40, 50), (60, 70, 90)

def panels(i, t, T):
    return [[(ONE, 'street', (540, 900))],
            [(ONE, 'basement', (540, 900))],
            [(ONE, 'r9_hall_night', (540, 900))],
            [(ONE, 'r9_desk_night', (540, 900))],
            [(ONE, 'speed', (40, 40, 52), (52, 52, 66))],
            [(ONE, 'speed', (40, 40, 52), (52, 52, 66))],
            [(ONE, 'office', (540, 900))],
            [(ONE, 'street', (540, 900), NIGHT)],
            [(ONE, 'bedroom', (540, 900))],
            [(ONE, 'porch_dawn', (540, 1000))],
            [(ONE, 'street', (540, 900), (255, 200, 150, 40))],
            [(ONE, 'speed', (24, 24, 32), (34, 34, 44))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['words'][5][0]],
            lambda: [g[1]['t0']],
            lambda: [g[0]['words'][7][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0']],
            lambda: [g[1]['words'][2][0]],
            lambda: [g[1]['words'][4][0], g[3]['t0']],
            lambda: [g[0]['words'][6][0], g[2]['t0']],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[0]['words'][6][0], g[2]['t0']],
            lambda: [g[1]['words'][5][0]],
            lambda: [g[2]['t0'], g[3]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[1], 'whoosh')], 4: lambda: [(pp[1], 'beep')], 5: lambda: [(pp[0], 'whoosh')], 7: lambda: [(pp[1], 'whirr')],
            10: lambda: [(pp[0], 'beep')], 11: lambda: [(pp[1], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def car(d, x, y, col=CAR, s=1.0, trunk=False, bag=False):
    """A sedan, side view, nose to the right; (x, y) is where the wheels touch the ground."""
    k = s
    c.poly(d, [(x - 260 * k, y - 60 * k), (x - 250 * k, y - 150 * k), (x - 120 * k, y - 160 * k), (x - 60 * k, y - 250 * k),
               (x + 110 * k, y - 250 * k), (x + 180 * k, y - 160 * k), (x + 270 * k, y - 140 * k), (x + 270 * k, y - 60 * k)], col, 7)
    c.poly(d, [(x - 40 * k, y - 230 * k), (x + 30 * k, y - 230 * k), (x + 30 * k, y - 165 * k), (x - 95 * k, y - 165 * k)], (170, 200, 220), 5)
    c.poly(d, [(x + 55 * k, y - 230 * k), (x + 100 * k, y - 230 * k), (x + 150 * k, y - 165 * k), (x + 55 * k, y - 165 * k)], (170, 200, 220), 5)
    if trunk:
        c.poly(d, [(x - 250 * k, y - 150 * k), (x - 300 * k, y - 300 * k), (x - 200 * k, y - 330 * k), (x - 130 * k, y - 160 * k)], col, 6)
        if bag: rrect(d, x - 240 * k, y - 210 * k, x - 140 * k, y - 140 * k, r=14, fill=(70, 90, 140), w=5)
    for wx in (x - 160 * k, x + 170 * k): circ(d, wx, y - 40 * k, 48 * k, fill=(26, 26, 30), w=6); circ(d, wx, y - 40 * k, 18 * k, fill=(150, 150, 160), w=3)

def handset(d, x, y, s=1.0):
    """A phone held at the ear."""
    rrect(d, x - 24 * s, y - 80 * s, x + 24 * s, y + 80 * s, r=16, fill=(226, 226, 232), w=6)

def keys(d, x, y):
    circ(d, x, y, 22, fill=None, outline=(200, 190, 120), w=6)
    for a in (40, 100):
        r = math.radians(a); ex, ey = x + 60 * math.cos(r), y + 60 * math.sin(r)
        line(d, [(x + 20 * math.cos(r), y + 20 * math.sin(r)), (ex, ey)], 12, (210, 210, 220))

def policy(d, k, sig=False, ring=0.0):
    """The life insurance policy, filling the panel."""
    if k <= 0.05: return
    w, h = 400 * k, 560 * k
    rrect(d, 540 - w, 1080 - h, 540 + w, 1080 + h, r=8, fill=(250, 248, 240), w=8)
    ctext(d, 540, 1080 - h + 70 * k, 'LIFE INSURANCE POLICY', int(46 * k), INK)
    rows = [('INSURED:', 'MIA'), ('BENEFIT:', '$2,000,000'), ('BENEFICIARY:', 'DANIEL')]
    for r, (a, b) in enumerate(rows):
        y = 1080 - h + (190 + r * 100) * k
        ctext(d, 540 - w + 50, y, a, int(36 * k), (90, 90, 100), anchor='lm')
        ctext(d, 540 + w - 50, y, b, int(44 * k), RED if r < 2 else INK, anchor='rm')
    for r in range(4): line(d, [(540 - w + 50, 1080 - h + (520 + r * 60) * k), (540 + w - 50 - r * 40, 1080 - h + (520 + r * 60) * k)], 8 * k, (200, 200, 206))
    sy = 1080 + h - 140 * k
    line(d, [(540 - 260 * k, sy + 30 * k), (540 + 260 * k, sy + 30 * k)], 5, INK)
    if sig:  # a stiff, careful signature: not hers
        pts = [(540 - 220 * k + j * 22 * k, sy - 10 * k + 22 * k * math.sin(j * 1.3)) for j in range(20)]
        line(d, pts, 7, (30, 50, 140))
        ctext(d, 540, sy + 70 * k, 'SIGNED: MIA', int(30 * k), (90, 90, 100))
    if ring > 0.05:
        for q in range(3): circ(d, 540, sy, (300 + q * 6) * ring, fill=None, outline=RED, w=8)

def wall_phone(d, x, y, ringing, t):
    rrect(d, x - 90, y - 150, x + 90, y + 150, r=20, fill=(236, 226, 200), w=7)
    for r in range(3):
        for q in range(3): circ(d, x - 40 + q * 40, y - 20 + r * 50, 12, fill=(200, 190, 170), w=3)
    if not ringing: rrect(d, x - 120, y - 190, x - 80, y + 40, r=16, fill=(236, 226, 200), w=6)
    elif int(t * 8) % 2:
        for s in (-1, 1): line(d, [(x + s * 120, y - 120), (x + s * 160, y - 160)], 8, INK); line(d, [(x + s * 130, y - 60), (x + s * 180, y - 70)], 8, INK)

def flashlight_beam(d, x, y, x1, y1):
    c.poly(d, [(x, y - 10), (x1, y1 - 120), (x1, y1 + 120), (x, y + 10)], (255, 246, 190), 0)

def cabinet(d, x, y, open_k):
    rrect(d, x - 150, y - 520, x + 150, y, r=6, fill=(120, 120, 128), w=7)
    for r in range(3):
        top = y - 500 + r * 170
        dx = 120 * open_k if r == 1 else 0
        rrect(d, x - 130 + dx, top, x + 130 + dx, top + 150, r=4, fill=(150, 150, 158), w=5)
        rrect(d, x - 40 + dx, top + 60, x + 40 + dx, top + 80, r=4, fill=(60, 60, 66), w=3)
        if r == 1 and open_k > 0.5:
            for f in range(4): rrect(d, x - 110 + dx + f * 12, top - 50 + f * 6, x + 90 + dx + f * 12, top + 10, r=3, fill=(230, 210, 150), w=3)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # home early: his truck is already in the driveway
        car(d, 760, 1760, TRUCK, 0.95)
        c.cast(d, 'mia', 250, 1840, s=1.1, la=-20, ra=-20, look=1, face='flat', t=t)
        sign(d, 540, 600, 'TUESDAY, 2:40 PM', 1, 48, (40, 44, 60), WHITE)
        if t > pp[0]: sign(d, 760, 1240, 'HOME EARLY?', min(1, pop(t, pp[0])), 46, YEL, INK)
    elif i == 1:
        # the garage: Daniel on the phone, his back half-turned; she's frozen in the doorway
        p = c.guy(d, 720, 1840, s=1.15, la=-20, ra=150, look=1, face='flat', t=t, **DANIEL)
        handset(d, p['rh'][0], p['rh'][1] - 30)
        c.cast(d, 'mia', 220, 1840, s=1.1, la=-20, ra=-150, look=1, face='scared', t=t)
        if t > pp[0]: sign(d, 700, 640, '"FRIDAY."', min(1, pop(t, pp[0])), 64, INK, WHITE)
        if t > pp[1]: sign(d, 600, 820, 'LIKE AN ACCIDENT', min(1, pop(t, pp[1])), 58, RED, WHITE)
    elif i == 2:
        # back against the hallway wall, holding her breath; then the fake arrival
        c.cast(d, 'mia', 540, 1840, s=1.25, la=-30, ra=30, look=0, face='scared' if t < pp[0] else 'worried', t=t)
        if t > pp[0]: sign(d, 540, 760, 'ACT NORMAL', min(1, pop(t, pp[0])), 64, YEL, INK)
    elif i == 3:
        # 2 AM, the home office: the filing cabinet drawer slides open
        cabinet(d, 760, 1800, min(1, max(0, (t - pp[0]) / 0.8)))
        c.cast(d, 'mia', 320, 1840, s=1.1, la=-20, ra=60, look=1, face='worried', t=t)
        sign(d, 540, 600, '2:07 AM', 1, 52, (40, 44, 60), WHITE)
    elif i == 4:
        policy(d, min(1, pop(t, pp[0], 0.4)), sig=False)
        if t > pp[1]: sign(d, 540, 1740, '$2,000,000', min(1, pop(t, pp[1])), 64, YEL, INK)
        if t > pp[2]: sign(d, 540, 400, 'ON ME.', min(1, pop(t, pp[2])), 72, RED, WHITE)
    elif i == 5:
        policy(d, 1, sig=True, ring=min(1, pop(t, pp[0])) if t > pp[0] else 0)
        if t > pp[0]: sign(d, 540, 1740, 'NOT MY HANDWRITING', min(1, pop(t, pp[0])), 54, RED, WHITE)
    elif i == 6:
        # the detective, unmoved
        rrect(d, 400, 1480, 1040, 1560, r=8, fill=(130, 100, 70), w=7)
        c.guy(d, 760, 1840, s=1.1, la=-20, ra=-20, look=-1, face='flat', t=t, **DET)
        rrect(d, 400, 1480, 1040, 1560, r=8, fill=(130, 100, 70), w=7)
        c.cast(d, 'mia', 240, 1840, s=1.1, la=-20, ra=60, look=1, face='worried' if t < pp[0] else 'annoyed', t=t)
        if t > pp[0]: sign(d, 600, 640, 'NOT A CRIME', min(1, pop(t, pp[0])), 60, INK, WHITE)
        if t > pp[1]: sign(d, 600, 820, 'BRING ME SOMETHING REAL', min(1, pop(t, pp[1])), 46, YEL, INK)
    elif i == 7:
        # the getaway bag in the trunk... then the engine won't turn over
        dead = t > pp[1]
        car(d, 640, 1780, CAR, 1.05, trunk=not dead, bag=not dead)
        c.cast(d, 'mia', 200, 1840, s=1.05, la=-20, ra=60 if not dead else -20, look=1, face='scared' if dead else 'flat', t=t)
        if t > pp[0] and not dead: sign(d, 540, 640, 'THURSDAY NIGHT', min(1, pop(t, pp[0])), 56, (40, 44, 60), WHITE)
        if dead: sign(d, 600, 640, "WON'T START", min(1, pop(t, pp[1])), 66, RED, WHITE)
    elif i == 8:
        # the nightstand: her phone is gone
        rrect(d, 640, 1500, 960, 1840, r=8, fill=(120, 86, 60), w=7)
        rrect(d, 700, 1470, 900, 1500, r=4, fill=(150, 110, 80), w=5)
        if t < pp[0]: rrect(d, 760, 1440, 840, 1475, r=8, fill=(30, 30, 36), w=4)
        c.cast(d, 'mia', 330, 1840, s=1.15, la=-20, ra=-20, look=1, face='scared' if t > pp[0] else 'flat', t=t)
        if t > pp[0]: sign(d, 600, 760, 'PHONE: GONE', min(1, pop(t, pp[0])), 64, RED, WHITE)
    elif i == 9:
        # Friday morning: a kiss on the forehead, keys in her hand
        p = c.cast(d, 'mia', 330, 1840, s=1.15, la=-20, ra=60, look=1, face='worried', t=t)
        c.guy(d, 740, 1840, s=1.2, la=-20, ra=-60, look=-1, face='smile', t=t, **DANIEL)
        if t > pp[0]: keys(d, p['rh'][0] + 10, p['rh'][1] + 10)
        if t > pp[1]: sign(d, 540, 640, '"BRAKES TOO."', min(1, pop(t, pp[1])), 66, INK, WHITE)
    elif i == 10:
        # the driveway: her car waiting; then the house phone rings
        car(d, 680, 1780, CAR, 1.05)
        p = c.cast(d, 'mia', 220, 1840, s=1.1, la=-20, ra=60, look=1 if t < pp[0] else -1, face='worried' if t < pp[0] else 'o', t=t)
        keys(d, p['rh'][0] + 10, p['rh'][1] + 10)
        if t > pp[0]: starburst(d, 300, 900, min(1, pop(t, pp[0])) * 0.9, 'RING!')
    else:
        # the kitchen landline, her ear to the receiver
        wall_phone(d, 860, 1250, False, t)
        p = c.cast(d, 'mia', 420, 1840, s=1.3, la=-20, ra=150, look=1, face='scared', t=t)
        handset(d, p['rh'][0], p['rh'][1] - 30, 1.2)
        line(d, [(p['rh'][0], p['rh'][1] + 50), (720, 1500), (780, 1350)], 6, (200, 190, 170))
        if t > pp[0]: sign(d, 540, 780, '"DON\'T GET IN THAT CAR."', min(1, pop(t, pp[0])), 46, INK, WHITE)
        if t > pp[1]: sign(d, 540, 960, 'I WAS HIS FIRST WIFE', min(1, pop(t, pp[1])), 54, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .95), (2, .9), (3, .9), (4, .95), (5, .9), (6, .95), (7, .3), (7, .95), (8, .9), (9, .95), (10, .9), (11, .5), (11, .97)])
