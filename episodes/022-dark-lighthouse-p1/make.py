"""The Dark Lighthouse, Part 1 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 1, ['SOMEONE IS IN', 'MY LIGHTHOUSE'], 'FOLLOW FOR PART 2', 1110
HOOK_Y = 960
SCENES = [
    [('creeped out', 'At 3:04 AM,'), ('creeped out', 'my lighthouse went dark.'), ('dramatic whisper', "I'm the only person on this island.")],
    [('nervous', 'I ran up all ninety stairs.'), ('creeped out', 'The lamp room door was locked.'), ('dramatic whisper', 'From the inside.')],
    [('scared', "Out in the fog, a ship's horn blew."), ('scared', 'Close.'), ('serious', 'No light, and it hits the rocks.')],
    [('determined', 'I pounded on the door.'), ('dramatic whisper', 'A voice answered.'), ('dramatic whisper', '"Go back to bed, Hale."')],
    [('creeped out', "It was my father's voice."), ('dramatic whisper', 'He kept this light before me.'), ('creeped out', 'He drowned twenty years ago.')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
CAP = (40, 52, 90)  # Hale's navy keeper's knit cap
# Dad twenty years ago (the photo): bald with dark sides, full beard, cream fisherman's sweater
DAD = dict(skin=(226, 180, 140), hair='bald', hair_col=(90, 64, 44), shirt=(236, 226, 200), top='sweater', pants=(50, 54, 70), mustache=True)

def panels(i, t, T):
    return [[(ONE, 'lighthouse_night', (640, 900))],
            [(ONE, 'lighthouse_stairs', (560, 1000))],
            [(ONE, 'lighthouse_night', (420, 1100), None, 1.25)],
            [(ONE, 'lighthouse_stairs', (700, 1000), (10, 14, 40, 60), 1.2)],
            [(TOP, 'speed', (30, 34, 50), (44, 48, 70)), (BOT, 'lighthouse_stairs', (760, 900), (10, 14, 40, 90))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][2][0], g[2]['t0']],
            lambda: [g[1]['words'][5][0], g[2]['t0']],
            lambda: [g[0]['words'][5][0], g[1]['t0'], g[2]['words'][4][0]],
            lambda: [g[0]['words'][1][0], g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['words'][1][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[0], 'whirr')], 1: lambda: [(0.05, 'step'), (0.4, 'step'), (0.75, 'step'), (pp[0], 'creak')],
            2: lambda: [(pp[0], 'whirr')], 3: lambda: [(pp[0], 'step'), (pp[0] + 0.3, 'step')]}.get(i, list)()

# ---------- props ----------
def beanie(d, p, s=1.0):
    """Navy knit keeper's cap on a guy() (p = what guy() returned)."""
    hx, top = p['head'][0], p['top']
    d.chord([P(hx - 84 * s), P(top - 40 * s), P(hx + 84 * s), P(top + 90 * s)], 180, 360, fill=CAP, outline=INK, width=P(6 * s))
    rrect(d, hx - 88 * s, top + 14 * s, hx + 88 * s, top + 44 * s, r=10, fill=(30, 40, 72), w=5 * s)
    for k in range(-3, 4): line(d, [(hx + k * 22 * s, top + 18 * s), (hx + k * 22 * s, top + 40 * s)], 3 * s, (60, 74, 120))

def beard(d, p, s=1.0, col=(90, 64, 44)):
    hx, hy = p['head']
    d.arc([P(hx - 70 * s), P(hy - 50 * s), P(hx + 70 * s), P(hy + 78 * s)], 10, 170, fill=col, width=P(26 * s))

def beam(d, x, y, k, side=-1):
    """A lighthouse beam fanning out from the lamp at (x, y); k = brightness 0..1. Drawn before figures."""
    if k <= 0.05: return
    a = int(110 * k)
    c.poly(d, [(x, y - 14), (x + side * 900, y - 160), (x + side * 900, y + 150), (x, y + 14)], (255, 240, 170, a), 0)
    circ(d, x, y, 58, fill=(255, 236, 150, int(220 * k)), w=0)

def ship(d, x, y, t, s=1.0):
    """A dark freighter in the fog, bow to the right, with its red side light and white mast light."""
    c.poly(d, [(x - 260 * s, y - 70 * s), (x + 230 * s, y - 70 * s), (x + 300 * s, y - 120 * s), (x + 250 * s, y + 10 * s), (x - 230 * s, y + 10 * s)], (58, 64, 80), 6)
    line(d, [(x - 250 * s, y - 50 * s), (x + 250 * s, y - 50 * s)], 8 * s, (190, 60, 50))
    c.poly(d, [(x - 200 * s, y - 70 * s), (x - 200 * s, y - 170 * s), (x - 60 * s, y - 170 * s), (x - 60 * s, y - 70 * s)], (80, 86, 100), 5)
    for k in range(3): rrect(d, x - 186 * s + k * 42 * s, y - 150 * s, x - 160 * s + k * 42 * s, y - 128 * s, r=3, fill=(250, 210, 120), w=2)
    line(d, [(x + 60 * s, y - 70 * s), (x + 60 * s, y - 250 * s)], 7 * s, INK)
    on = 0.6 + 0.4 * math.sin(t * 6)
    circ(d, x + 60 * s, y - 256 * s, 14 * s, fill=(255, 255, 240), w=3)
    circ(d, x + 230 * s, y - 86 * s, 14 * s, fill=(int(200 + 55 * on), 40, 40), w=3)

def fog_band(d, y, t, a=110):
    for k in range(6):
        x = (k * 260 + t * 40) % 1400 - 200
        d.ellipse([P(x - 260), P(y - 50 + 14 * math.sin(k)), P(x + 260), P(y + 50)], fill=(170, 186, 200, a))

def door_shake(t, t0, t1):
    return 7 * math.sin(t * 70) if t0 < t < t1 else 0

def photo(d, x, y, w, h, t, plaque=None, k=1.0):
    """A framed old photo of Dad in his keeper's sweater in front of the tower."""
    rrect(d, x - w / 2 - 30, y - h / 2 - 30, x + w / 2 + 30, y + h / 2 + 30, r=8, fill=(120, 82, 50), w=8)
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=2, fill=(214, 196, 160), w=5)
    # the tower behind him, sepia
    tx = x + w * 0.28
    c.poly(d, [(tx - 40, y - h / 2 + 60), (tx + 40, y - h / 2 + 60), (tx + 58, y + h / 2 - 10), (tx - 58, y + h / 2 - 10)], (176, 150, 116), 4)
    for j in range(3): d.rectangle([P(tx - 44 - j * 4), P(y - h / 2 + 120 + j * 120), P(tx + 44 + j * 4), P(y - h / 2 + 170 + j * 120)], fill=(140, 100, 76))
    p = c.guy(d, x - w * 0.16, y + h / 2 - 20, s=1.0, la=-30, ra=30, face='smile', t=0, **DAD)
    beard(d, p, 1.0)
    if plaque and k > 0.05:
        sign(d, x, y + h / 2 + 30, plaque, k, 44, (60, 44, 30), YEL)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP
    if i == 0:
        # frame one: the beam is still sweeping, then cuts out; Hale on the rocks staring up at the dead lamp
        lx, ly = M[0](760, 471)
        # the beam stutters from frame one (something is wrong), then dies on "went dark"
        on = 0 if t > pp[0] else (0.25 if int(t * 7) % 3 == 1 else 1.0)
        beam(d, lx, ly, on, -1)
        if on <= 0.05: circ(d, lx, ly, 30, fill=(20, 26, 40, 200), w=0)
        p = c.cast(d, 'hale', 330, 1790, s=1.25, la=-150, ra=60, look=1, face=f, t=t)
        beanie(d, p, 1.25)
        starburst(d, lx - 120, ly + 170, min(1, pop(t, pp[0])), 'CLICK.', (200, 210, 230))
        sign(d, 800, 1290, '3:04 AM', min(1, pop(t, 0.05)), 64, (40, 44, 60), YEL)
        if t > pp[1]: sign(d, 540, 820, 'NOBODY ELSE HERE', min(1, pop(t, pp[1])), 50, RED, WHITE)
    elif i == 1:
        # the top landing: he comes up the last stairs, grabs the handle; it won't turn; light under the door
        k = min(1, t / 0.9)
        x = 200 + 280 * k
        dx = door_shake(t, pp[0], pp[0] + 0.5)
        hx, hy = M[0](632 + dx, 820)
        p = c.cast(d, 'hale', x, 1760 - 60 * (1 - k), s=1.4, la=-20, ra=80 if k >= 1 else 40, look=1, face=f, t=t, lean=10 * (1 - k))
        beanie(d, p, 1.4)
        if t > pp[0]: sign(d, 760, 560, 'LOCKED', min(1, pop(t, pp[0])), 64, (40, 44, 60), WHITE)
        if t > pp[1]: sign(d, 760, 690, 'FROM THE INSIDE', min(1, pop(t, pp[1])), 56, RED, WHITE)
    elif i == 2:
        # the bay: a freighter's lights coming out of the fog toward the rocks
        k = min(1, t / T['dur'])
        ship(d, 270 + 120 * k, 1300, t, 1.3)
        fog_band(d, 1330, t, 60)
        if t > pp[0]: starburst(d, 330, 820, min(1, pop(t, pp[0])), 'HOOOONK!', YEL)
        if t > pp[1]: sign(d, 780, 860, 'CLOSE.', min(1, pop(t, pp[1])), 60, (40, 44, 60), WHITE)
        if t > pp[2]: sign(d, 600, 1580, 'THE ROCKS!', min(1, pop(t, pp[2])), 62, RED, WHITE)
    elif i == 3:
        # pounding on the iron door; then the voice from behind it, the light underneath flickering
        bang = pp[0] < t < g[0]['t1'] + 0.2
        p = c.cast(d, 'hale', 400, 1760, s=1.45, la=-20, ra=(100 if int(t * 6) % 2 else 135) if bang else 60, look=1, face=f, t=t)
        beanie(d, p, 1.45)
        if bang: starburst(d, 760, 900, min(1, pop(t, pp[0])), 'BANG! BANG!', YEL)
        if t > pp[2]:
            k = min(1, pop(t, pp[2]))
            sign(d, 700, 560, '"GO BACK TO BED,', k, 54, WHITE, INK)
            sign(d, 700, 680, 'HALE."', k, 54, WHITE, INK)
    else:
        # top: the old photo of Dad at this lighthouse; bottom: Hale frozen at the door
        photo(d, 540, 640, 420, 460, t, 'LOST AT SEA, 2006' if t > pp[2] else None, min(1, pop(t, pp[2])))
        if t > pp[0] and t < pp[2]: sign(d, 700, 1120, "DAD'S VOICE", min(1, pop(t, pp[0])), 52, RED, WHITE)
        p = c.cast(d, 'hale', 320, 1790, s=1.25, la=-20, ra=20, look=1, face=f, t=t)
        beanie(d, p, 1.25)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .3), (0, .9), (1, .4), (1, .9), (2, .5), (2, .95), (3, .5), (3, .95), (4, .3), (4, .7), (4, .99)])
