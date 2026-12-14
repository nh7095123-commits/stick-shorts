"""The 911 Call From My Own Address, Part 1 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 1, ['A 911 CALL CAME', 'FROM MY HOUSE'], 'FOLLOW FOR PART 2', 1110
HOOK_Y = 640
SCENES = [
    [('serious', "I'm a 911 dispatcher."), ('creeped out', 'At 3:12 AM, a call came in from my own address.'), ('dramatic whisper', 'I live alone.')],
    [('nervous', 'A little girl whispered,'), ('dramatic whisper', '"There\'s a man in the closet."'), ('scared', 'Then the line went dead.')],
    [('determined', 'I sent police to my house.'), ('nervous', 'Doors locked.'), ('nervous', 'Nobody inside.')],
    [('dramatic whisper', 'Then the officer opened my bedroom closet.'), ('dramatic whisper', 'He went quiet.')],
    [('nervous', '"Ma\'am... how long have you lived here?"'), ('confused', '"Six years."'), ('creeped out', '"Then who\'s been sleeping in your walls?"')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
ADDR = '22 WREN ST'
# one-off cast: the responding officer (navy uniform, cap, buzz cut, moustache)
COP = dict(skin=(196, 140, 104), hair='buzz', hair_col=(40, 30, 26), shirt=(40, 58, 110), top='shirt', pants=(30, 36, 60), mustache=True)
CAR = (238, 238, 242)

def panels(i, t, T):
    return [[(ONE, 'dispatch_night', (540, 960))],
            [(ONE, 'dispatch_night', (300, 900), (10, 14, 40, 90), 1.35)],
            [(ONE, 'old_house_night', (540, 960))],
            [(ONE, 'mia_room_night', (420, 960), (10, 14, 40, 110))],
            [(TOP, 'speed', (30, 26, 34), (40, 34, 44)), (BOT, 'dispatch_night', (540, 900), (10, 14, 40, 60))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0'], g[1]['words'][9][0], g[2]['t0']],
            lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(0.05, 'beep')], 1: lambda: [(pp[1], 'beep')], 3: lambda: [(pp[0], 'creak')]}.get(i, list)()

# ---------- props ----------
def headset(d, p, s=1.0):
    """Dispatcher headset on a figure (p = what girl() returned): band over the head, ear cup, boom mic."""
    hx, hy = p['head']; top = p['top']
    d.arc([P(hx - 80 * s), P(top - 6 * s), P(hx + 80 * s), P(hy + 70 * s)], 190, 350, fill=INK, width=P(12 * s))
    rrect(d, hx - 96 * s, hy - 26 * s, hx - 66 * s, hy + 30 * s, r=10, fill=(50, 50, 60), w=5 * s)
    line(d, [(hx - 80 * s, hy + 20 * s), (hx - 50 * s, hy + 62 * s), (hx - 10 * s, hy + 70 * s)], 7 * s, INK)
    circ(d, hx - 6 * s, hy + 70 * s, 9 * s, fill=(50, 50, 60), w=4 * s)

def monitor(d, x0, y0, x1, y1, t, state, k=1.0):
    """The dispatch screen: an incoming call card. state: 'ring' | 'home' | 'dead'."""
    if k <= 0.05: return
    cx = (x0 + x1) / 2
    rrect(d, cx - 40, y1, cx + 40, y1 + 70, r=6, fill=(60, 60, 70), w=6)
    rrect(d, cx - 120, y1 + 60, cx + 120, y1 + 86, r=8, fill=(60, 60, 70), w=6)
    rrect(d, x0, y0, x1, y1, r=18, fill=(30, 32, 40), w=9)
    rrect(d, x0 + 22, y0 + 22, x1 - 22, y1 - 22, r=8, fill=(14, 30, 48), w=4)
    w = x1 - x0
    if state == 'dead':
        ctext(d, cx, y0 + 80, 'CALL ENDED', 46, (150, 160, 170))
        ctext(d, cx, y0 + 170, 'CALLER: ' + ADDR, 34, (150, 160, 170))
        line(d, [(x0 + 50, y1 - 90), (x1 - 50, y1 - 90)], 8, (80, 220, 120))
        return
    flash = int(t * 4) % 2 == 0
    rrect(d, x0 + 40, y0 + 42, x1 - 40, y0 + 118, r=10, fill=RED if flash else (150, 30, 30), w=4)
    ctext(d, cx, y0 + 80, 'INCOMING 911', 46, WHITE)
    ctext(d, cx, y0 + 165, '03:12 AM', 40, (150, 200, 230))
    ctext(d, cx, y0 + 225, 'CALLER:', 32, (150, 160, 170))
    ctext(d, cx, y0 + 275, ADDR, 46, YEL)
    # a little waveform: someone is on the line
    for j in range(14):
        h = 10 + 26 * abs(math.sin(t * 9 + j * 0.9))
        xx = x0 + 60 + j * (w - 120) / 13
        line(d, [(xx, y1 - 66 - h * 0.8), (xx, y1 - 66 + h * 0.8)], 8, (80, 220, 120))

def light_bar(d, x, y, t):
    on = int(t * 5) % 2
    rrect(d, x - 70, y - 22, x, y + 4, r=8, fill=RED if on else (110, 30, 30), w=5)
    rrect(d, x, y - 22, x + 70, y + 4, r=8, fill=(60, 90, 220) if not on else (30, 40, 100), w=5)

def police_car(d, x, y, t, s=1.0):
    """Patrol car, side view, nose to the left; (x, y) is where the wheels touch the ground."""
    k = s
    c.poly(d, [(x + 260 * k, y - 60 * k), (x + 250 * k, y - 150 * k), (x + 120 * k, y - 160 * k), (x + 60 * k, y - 250 * k),
               (x - 110 * k, y - 250 * k), (x - 180 * k, y - 160 * k), (x - 270 * k, y - 140 * k), (x - 270 * k, y - 60 * k)], CAR, 7)
    c.poly(d, [(x - 270 * k, y - 120 * k), (x + 255 * k, y - 120 * k), (x + 258 * k, y - 85 * k), (x - 270 * k, y - 85 * k)], (30, 40, 80), 0)
    c.poly(d, [(x + 40 * k, y - 230 * k), (x - 30 * k, y - 230 * k), (x - 30 * k, y - 165 * k), (x + 95 * k, y - 165 * k)], (150, 180, 210), 5)
    c.poly(d, [(x - 55 * k, y - 230 * k), (x - 100 * k, y - 230 * k), (x - 150 * k, y - 165 * k), (x - 55 * k, y - 165 * k)], (150, 180, 210), 5)
    light_bar(d, x, y - 262 * k, t)
    for wx in (x + 160 * k, x - 170 * k): circ(d, wx, y - 40 * k, 48 * k, fill=(26, 26, 30), w=6); circ(d, wx, y - 40 * k, 18 * k, fill=(150, 150, 160), w=3)

def cap(d, p, s=1.0):
    """Police cap on a guy() (p = what guy() returned)."""
    hx, top = p['head'][0], p['top']
    c.poly(d, [(hx - 82 * s, top + 34 * s), (hx - 70 * s, top - 26 * s), (hx + 70 * s, top - 26 * s), (hx + 82 * s, top + 34 * s)], (30, 40, 80), 6 * s)
    rrect(d, hx - 96 * s, top + 26 * s, hx + 96 * s, top + 46 * s, r=8, fill=(20, 22, 30), w=5 * s)
    circ(d, hx, top + 4 * s, 14 * s, fill=YEL, w=4 * s)

def flashlight(d, hx, hy, tx, ty, k=1.0):
    """Torch at the hand (hx, hy) with a soft beam to (tx, ty). Draw it before the figure so the beam stays behind faces."""
    if k <= 0.05: return
    a = math.atan2(ty - hy, tx - hx); n = (-math.sin(a), math.cos(a))
    c.poly(d, [(hx + n[0] * 10, hy + n[1] * 10), (tx + n[0] * 150 * k, ty + n[1] * 150 * k), (tx - n[0] * 150 * k, ty - n[1] * 150 * k),
               (hx - n[0] * 10, hy - n[1] * 10)], (255, 246, 190, 120), 0)

def torch(d, hx, hy, ang):
    a = math.radians(ang)
    line(d, [(hx - 20 * math.cos(a), hy - 20 * math.sin(a)), (hx + 40 * math.cos(a), hy + 40 * math.sin(a))], 22, INK)
    line(d, [(hx - 18 * math.cos(a), hy - 18 * math.sin(a)), (hx + 38 * math.cos(a), hy + 38 * math.sin(a))], 12, (70, 70, 80))

def closet(d, x0, y0, x1, y1, open_k, hole=False, t=0):
    """A bedroom closet: frame, the door swinging open to the left, hanging clothes; hole = a dark gap in the back wall."""
    rrect(d, x0 - 24, y0 - 24, x1 + 24, y1, r=4, fill=(236, 232, 222), w=7)
    rrect(d, x0, y0, x1, y1, r=2, fill=(26, 24, 30), w=6)
    if open_k > 0.05:
        line(d, [(x0 + 20, y0 + 70), (x1 - 20, y0 + 70)], 10, (150, 150, 160))
        cols = [(180, 70, 80), (70, 110, 170), (210, 190, 120), (90, 140, 100), (150, 100, 160)]
        for j, col in enumerate(cols):
            cx = x0 + 60 + j * (x1 - x0 - 120) / 4 + (60 if hole and j >= 2 else 0) - (20 if hole and j < 2 else 0)
            line(d, [(cx, y0 + 70), (cx, y0 + 100)], 5, (150, 150, 160))
            c.poly(d, [(cx - 34, y0 + 100), (cx + 34, y0 + 100), (cx + 44, y0 + 330), (cx - 44, y0 + 330)], col, 5)
        if hole:  # a ragged opening low in the back wall, darker than the dark
            pts = [(x0 + 70 + 140 * (0.5 + 0.5 * math.cos(math.radians(a))) + 8 * math.sin(a * 0.31),
                    y1 - 210 + 130 * math.sin(math.radians(a)) + 6 * math.cos(a * 0.7)) for a in range(0, 360, 20)]
            c.poly(d, pts, (6, 6, 8), 5, outline=(90, 80, 70))
            # the corner of a sleeping bag just inside
            c.poly(d, [(x0 + 120, y1 - 120), (x0 + 230, y1 - 150), (x0 + 250, y1 - 110), (x0 + 140, y1 - 92)], (90, 120, 80), 4)
    # the door, hinged on the left, swinging toward us
    dw = (x1 - x0) * (1 - 0.82 * open_k)
    c.poly(d, [(x0, y0), (x0 + dw, y0 + 30 * open_k), (x0 + dw, y1 - 30 * open_k), (x0, y1)], (244, 240, 232), 6)
    circ(d, x0 + dw - 26 * (1 - open_k) - 10, (y0 + y1) / 2, 9, fill=(200, 180, 120), w=4)

def radio(d, hx, hy):
    rrect(d, hx - 18, hy - 56, hx + 18, hy + 20, r=8, fill=(40, 40, 46), w=5)
    line(d, [(hx + 8, hy - 56), (hx + 8, hy - 86)], 6, INK)

from PIL import Image, ImageDraw
_scratch = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
def hand(x, y, kw):
    """Where a guy()'s right hand lands, without drawing him (so a beam can go behind him)."""
    return c.guy(_scratch, x, y, **kw)['rh']

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # frame one: the dispatch screen already flashing a 911 call; then she sees whose address it is
        state = 'home' if t > pp[0] else 'ring'
        monitor(d, 540, 900, 1020, 1330, t, state)
        p = c.cast(d, 'mia', 270, 1800, s=1.35, la=-20, ra=70, look=1, face=f, t=t)
        headset(d, p, 1.35)
        if t > pp[0]: sign(d, 780, 1440, 'MY ADDRESS!', min(1, pop(t, pp[0])), 58, RED, WHITE)
        if t > pp[2]: sign(d, 540, 520, 'I LIVE ALONE', min(1, pop(t, pp[2])), 58, (40, 44, 60), WHITE)
    elif i == 1:
        # close on her, hand pressed to the earpiece; the whisper comes through; then a flat line
        dead = t > pp[1]
        monitor(d, 580, 1000, 1030, 1420, t, 'dead' if dead else 'home')
        p = c.cast(d, 'mia', 300, 1800, s=1.45, la=-20, ra=160, look=1, face=f, t=t)
        headset(d, p, 1.45)
        if t > pp[0] and not dead:
            k = min(1, pop(t, pp[0]))
            sign(d, 600, 560, '"THERE\'S A MAN', k, 56, WHITE, INK)
            sign(d, 600, 680, 'IN THE CLOSET."', k, 56, WHITE, INK)
        if dead: sign(d, 600, 620, 'LINE DEAD', min(1, pop(t, pp[1])), 70, RED, WHITE)
    elif i == 2:
        # her house at night, a patrol car outside, the officer at the locked door with his torch
        tt = min(1, pop(t, pp[0]))
        police_car(d, 770, 1690, t, 0.95)
        kw = dict(s=1.35, la=-20, ra=60, look=1, face='flat', t=t, **COP)
        h = hand(250, 1800, kw)
        flashlight(d, h[0] + 30, h[1] - 20, 600, 1000, tt)
        p = c.guy(d, 250, 1800, **kw)
        cap(d, p, 1.35); torch(d, p['rh'][0], p['rh'][1], -50)
        if t > pp[1]: sign(d, 540, 560, 'DOORS LOCKED', min(1, pop(t, pp[1])), 60, (40, 44, 60), WHITE)
        if t > pp[2]: sign(d, 540, 700, 'NOBODY INSIDE', min(1, pop(t, pp[2])), 60, RED, WHITE)
    elif i == 3:
        # her bedroom: the officer pulls the closet door open and goes still
        ok = min(1, max(0, (t - pp[0]) / 0.7))
        closet(d, 580, 780, 960, 1660, ok)
        kw = dict(s=1.35, la=-20, ra=70, look=1, face='flat' if t < pp[1] else 'worried', t=t, **COP)
        h = hand(280, 1800, kw)
        flashlight(d, h[0] + 30, h[1] - 10, 760, 1300, ok)
        p = c.guy(d, 280, 1800, **kw)
        cap(d, p, 1.35); torch(d, p['rh'][0], p['rh'][1], -15)
        if t > pp[1]: sign(d, 540, 560, 'HE WENT QUIET.', min(1, pop(t, pp[1])), 58, (40, 44, 60), WHITE)
    else:
        # top: inside the closet, the clothes pushed aside, a hole in the back wall; he radios her
        closet(d, 540, 400, 960, 950, 1, hole=True, t=t)
        p = c.guy(d, 270, 940, s=1.0, la=-20, ra=150, look=1, face='worried', t=t, **COP)
        cap(d, p, 1.0); radio(d, p['rh'][0], p['rh'][1] - 10)
        # bottom: her at the dispatch desk
        q = c.cast(d, 'mia', 260, 1800, s=1.25, la=-20, ra=160, look=1, face=f, t=t)
        headset(d, q, 1.25)
        if t > pp[0] and t < pp[1]:
            k = min(1, pop(t, pp[0]))
            sign(d, 680, 1260, '"HOW LONG HAVE', k, 46, WHITE, INK)
            sign(d, 680, 1370, 'YOU LIVED HERE?"', k, 46, WHITE, INK)
        if t > pp[1] and t < pp[2]: sign(d, 720, 1260, '"SIX YEARS."', min(1, pop(t, pp[1])), 52, YEL, INK)
        if t > pp[2]:
            k = min(1, pop(t, pp[2]))
            sign(d, 660, 1260, "WHO'S BEEN SLEEPING", k, 46, RED, WHITE)
            sign(d, 660, 1370, 'IN YOUR WALLS?', k, 46, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .5), (0, .95), (1, .4), (1, .9), (2, .5), (2, .95), (3, .5), (3, .95), (4, .3), (4, .7), (4, .99)])
