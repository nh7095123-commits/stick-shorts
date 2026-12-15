"""The 911 Call From My Own Address, Part 3 (comic style, adult thriller, open ending). Usage: make.py preview | render [--force]"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 3, ['THEY CAUGHT HIM.', 'THEN MY PHONE RANG.'], 'WHO CALLED HER?', 1060
END_DELAY, END_SIZE = 0.25, 70
HOOK_Y = 560
SCENES = [
    [('serious', 'Someone had been hiding in my walls'), ('creeped out', 'for six years.'), ('determined', 'Police set a trap.')],
    [('dramatic whisper', 'Night three, the closet door creaked.'), ('shocked', 'They tackled him.')],
    [('creeped out', 'Gray hair.'), ('creeped out', 'Calm smile.')],
    [('serious', 'In the cruiser, he only said one thing:'), ('dramatic whisper', '"I\'m not the one who called you."')],
    [('nervous', "I didn't sleep that night."), ('dramatic whisper', 'At 3:12 AM,'), ('scared', 'my work phone lit up.')],
    [('scared', 'Incoming 911 call.'), ('creeped out', 'From my address.')],
    [('dramatic whisper', 'I was standing in my kitchen.'), ('scared', 'The phone was ringing...'), ('creeped out', 'in my closet.')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
ADDR = '22 WREN ST'
COP = dict(skin=(196, 140, 104), hair='buzz', hair_col=(40, 30, 26), shirt=(40, 58, 110), top='shirt', pants=(30, 36, 60), mustache=True)
OLD = dict(skin=(228, 190, 160), hair='swept', hair_col=(188, 188, 194), shirt=(70, 84, 70), top='sweater', pants=(66, 62, 60))  # the man in the walls (one-off)
CAR = (238, 238, 242)
NIGHT = (10, 14, 40, 110)
DARK = (8, 10, 30, 170)
KIT = ((22, 28, 52), (22, 28, 52))

def panels(i, t, T):
    return [[(ONE, 'mia_room_night', (420, 960), NIGHT)],
            [(ONE, 'mia_room_night', (420, 960), NIGHT)],
            [(ONE, 'speed', (26, 30, 52), (36, 40, 66))],
            [(TOP, 'old_house_night', (540, 1000), None), (BOT, 'speed', (20, 24, 40), (30, 34, 54))],
            [(ONE, 'speed', *KIT)],
            [(ONE, 'speed', (14, 18, 34), (22, 26, 46))],
            [(TOP, 'speed', *KIT), (BOT, 'mia_room_night', (420, 960), DARK)]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][2][0], g[0]['words'][5][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[0]['words'][2][0], g[1]['t0']],
            lambda: [g[1]['t0'], g[2]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[1]['t0'], g[2]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[1] - 0.1, 'creak'), (pp[2], 'step')], 4: lambda: [(pp[1], 'beep')],
            6: lambda: [(pp[0], 'beep'), (pp[0] + 0.45, 'beep'), (pp[1], 'beep')]}.get(i, list)()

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



def eyes_in_hole(d, x0, y1, k, t):
    """Two pale eyes low in the hole of her closet's back wall (closet() puts the hole at x0+70..x0+210, about y1-210)."""
    if k <= 0.05: return
    blink = ((t + 1.3) % 2.6) < 0.1
    for dx in (112, 172):
        if blink: line(d, [(x0 + dx - 14, y1 - 214), (x0 + dx + 14, y1 - 214)], 5, (235, 235, 210))
        else: d.ellipse([P(x0 + dx - 15), P(y1 - 214 - 9 * k), P(x0 + dx + 15), P(y1 - 214 + 9 * k)], fill=(240, 240, 215))

def phone(d, cx, cy, s, t, state='dark', k=1.0):
    """Her work phone. state: 'dark' | 'ring' (INCOMING 911 from her own address)."""
    if k <= 0.05: return
    s = s * (0.7 + 0.3 * k)
    w, h = 150 * s, 290 * s
    if state == 'ring':
        cx += 4 * s * math.sin(t * 60)  # buzzing
        for side in (-1, 1):  # vibration marks on both sides
            for j in range(3):
                r = (60 + j * 40) * s
                a0, a1 = (-35, 35) if side > 0 else (145, 215)
                d.arc([P(cx + side * w - r), P(cy - r), P(cx + side * w + r), P(cy + r)], a0, a1, fill=YEL, width=P(7 * s))
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=34 * s, fill=(26, 26, 32), w=8 * s)
    rrect(d, cx - w + 16 * s, cy - h + 40 * s, cx + w - 16 * s, cy + h - 40 * s, r=12 * s, fill=(14, 30, 48) if state == 'ring' else (10, 10, 14), w=3 * s)
    if state != 'ring': return
    flash = int(t * 4) % 2 == 0
    rrect(d, cx - w + 30 * s, cy - h + 64 * s, cx + w - 30 * s, cy - h + 150 * s, r=10 * s, fill=RED if flash else (150, 30, 30), w=4 * s)
    ctext(d, cx, cy - h + 107 * s, 'INCOMING 911', 30 * s, WHITE)
    ctext(d, cx, cy - h + 200 * s, '03:12 AM', 30 * s, (150, 200, 230))
    ctext(d, cx, cy - 30 * s, 'CALLER:', 26 * s, (150, 160, 170))
    ctext(d, cx, cy + 20 * s, ADDR, 34 * s, YEL)
    ctext(d, cx, cy + 66 * s, '(HOME)', 28 * s, YEL)
    circ(d, cx - 70 * s, cy + h - 100 * s, 34 * s, fill=(60, 190, 100), w=4 * s)
    circ(d, cx + 70 * s, cy + h - 100 * s, 34 * s, fill=RED, w=4 * s)

def kitchen(d, x0, y0, x1, y1, t, clock=None):
    """Her kitchen at night, drawn in the panel (no background image for it): window with the moon, cabinets, counter, fridge, a dark doorway."""
    W_, H_ = x1 - x0, y1 - y0
    X = lambda u: x0 + u * W_; Y = lambda v: y0 + v * H_
    rrect(d, x0, Y(0.70), x1, y1, r=0, fill=(30, 36, 60), outline=None, w=0)  # floor
    for j in range(1, 6): line(d, [(x0, Y(0.70 + j * 0.06)), (x1, Y(0.70 + j * 0.06))], 3, (40, 48, 76))
    # window with the moon
    rrect(d, X(0.06), Y(0.16), X(0.42), Y(0.40), r=6, fill=(26, 44, 86), w=8)
    circ(d, X(0.30), Y(0.22), 0.035 * W_, fill=(240, 236, 210), w=3)
    line(d, [(X(0.24), Y(0.16)), (X(0.24), Y(0.40))], 7); line(d, [(X(0.06), Y(0.28)), (X(0.42), Y(0.28))], 7)
    # upper cabinets
    for j in range(2): rrect(d, X(0.46 + j * 0.13), Y(0.14), X(0.58 + j * 0.13), Y(0.34), r=6, fill=(46, 70, 96), w=6)
    # counter and lower cabinets
    rrect(d, x0, Y(0.47), X(0.74), Y(0.51), r=4, fill=(220, 214, 196), w=6)
    rrect(d, x0, Y(0.51), X(0.74), Y(0.70), r=0, fill=(40, 62, 88), w=6)
    for j in range(4):
        rrect(d, X(0.02 + j * 0.18), Y(0.53), X(0.18 + j * 0.18), Y(0.68), r=6, fill=(46, 70, 96), w=4)
        line(d, [(X(0.15 + j * 0.18), Y(0.57)), (X(0.15 + j * 0.18), Y(0.62))], 6, (200, 180, 120))
    # microwave with its clock
    rrect(d, X(0.48), Y(0.38), X(0.70), Y(0.47), r=6, fill=(60, 64, 74), w=6)
    rrect(d, X(0.62), Y(0.40), X(0.69), Y(0.45), r=3, fill=(10, 14, 20), w=3)
    if clock: ctext(d, X(0.655), Y(0.425), clock, 0.032 * H_ * 1.1, (90, 240, 140))
    # dark doorway on the right, toward the bedroom
    rrect(d, X(0.78), Y(0.20), X(0.97), Y(0.70), r=4, fill=(6, 6, 12), w=8)

def ring_glow(d, x0, y0, x1, y1, t, k=1.0):
    """Light from a ringing phone leaking around a closed closet door."""
    if k <= 0.05: return
    pulse = 0.5 + 0.5 * abs(math.sin(t * 7))
    a = int(230 * k * pulse)
    c.poly(d, [(x0 + 10, y1), (x1 - 10, y1), (x1 + 120, y1 + 60), (x0 - 120, y1 + 60)], (255, 236, 160, a // 3), 0)  # light spilling onto the floor
    for wdt, al in ((40, a // 4), (18, a)):
        line(d, [(x0 + 4, y1 - 6), (x1 - 4, y1 - 6)], wdt, (255, 236, 160, al))
        line(d, [(x1 - 8, y0 + 10), (x1 - 8, y1 - 10)], wdt, (255, 236, 160, al))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # frame one: her open closet, the hole low in the back wall, and two eyes in it; an officer crouched by her bed
        closet(d, 580, 760, 980, 1640, 1, hole=True, t=t)
        eyes_in_hole(d, 580, 1640, 1, t)
        c.cast(d, 'mia', 170, 1830, s=1.15, la=-150, ra=-30, look=1, face=f, t=t + 0.5)  # no blink on frame one
        if t > pp[0]: sign(d, 540, 560 if t > 1.8 else 1760, '6 YEARS', min(1, pop(t, pp[0])), 70, RED, WHITE)
        if t > pp[1]:
            k = min(1, pop(t, pp[1]))
            p = c.guy(d, 420, 1830, s=1.0 * (0.6 + 0.4 * k), la=-60, ra=60, look=1, face='flat', t=t, **COP); cap(d, p, 1.0 * (0.6 + 0.4 * k))
            sign(d, 540, 680, 'THE TRAP', k, 60, (40, 44, 60), WHITE)
    elif i == 1:
        # night three: the closet door creaks open; the officer lunges and pins the man in the doorway
        ok = 0 if t < pp[0] else min(0.55, (t - pp[0]) / 1.6)
        tackled = t > pp[2]
        closet(d, 580, 760, 980, 1640, ok, hole=True, t=t)
        if t > pp[0] and not tackled:
            eyes_in_hole(d, 580, 1640, 1, t)
        if t > pp[1] and not tackled: sign(d, 540, 560, 'NIGHT 3', min(1, pop(t, pp[1])), 60, YEL, INK)
        if t > pp[0] + 0.3 and not tackled:
            starburst(d, 820, 680, min(1, pop(t, pp[0] + 0.3)), 'CREAK')
        if tackled:
            k = min(1, pop(t, pp[2]))
            # the man, half out of the closet, pushed down to his knees
            c.guy(d, 770, 1720, s=1.1, la=-135, ra=135, ll=-20, rl=20, look=-1, face='smile', t=t, **OLD)  # hands up, still smiling
            p = c.guy(d, 400, 1820, s=1.25, la=40, ra=80, lean=50 * k, look=1, face='annoyed', t=t, **COP); cap(d, p, 1.25)
            starburst(d, 540, 640, k, 'GOT HIM!')
    elif i == 2:
        # close-up: grey hair, then the calm smile
        p = c.guy(d, 540, 2200, s=2.6, la=-10, ra=10, look=0, face='flat' if t < pp[1] else 'smile', t=t, **OLD)
        if t > pp[0]: sign(d, 540, 560, 'GRAY HAIR', min(1, pop(t, pp[0])), 64, (40, 44, 60), WHITE)
        if t > pp[1]: sign(d, 540, 1640, 'CALM SMILE', min(1, pop(t, pp[1])), 64, RED, WHITE)
    elif i == 3:
        # top: the cruiser outside her house; bottom: him in the back seat, saying it
        police_car(d, 560, 860, t, 1.25)
        c.guy(d, 360, 2160, s=2.0, la=-10, ra=10, look=1, face='smile', t=t, **OLD)
        for j in range(5): line(d, [(760 + j * 60, 1000), (760 + j * 60, 1840)], 8, (90, 96, 110))  # the cage, beside him
        line(d, [(760, 1000), (1000, 1000)], 8, (90, 96, 110))
        if t > pp[0]: sign(d, 540, 560, 'IN THE CRUISER', min(1, pop(t, pp[0])), 50, (40, 44, 60), WHITE)
        if t > pp[1]:
            k = min(1, pop(t, pp[1]))
            sign(d, 560, 1090, '"I\'M NOT THE ONE', k, 54, WHITE, INK)
            sign(d, 560, 1200, 'WHO CALLED YOU."', k, 54, WHITE, INK)
    elif i == 4:
        # her kitchen, 3:12 AM: awake in pyjamas with a mug; the work phone on the counter lights up
        clock = '3:11' if t < pp[0] else '3:12'
        kitchen(d, 26, 60, 1054, 1860, t, clock)
        ringing = t > pp[1]
        phone(d, 400, 760, 0.5, t, 'ring' if ringing else 'dark')
        c.cast(d, 'mia', 330, 1760, s=1.35, la=-30, ra=-140 if ringing else 30, look=1, face=f, t=t, pj=True)
        if t > pp[0]: sign(d, 300, 560, '3:12 AM', min(1, pop(t, pp[0])), 64, RED, WHITE)
        if ringing: starburst(d, 830, 1160, min(1, pop(t, pp[1])), 'BZZT!')
    elif i == 5:
        # the phone close up, in her hand: the call is from her own house
        phone(d, 540, 1020, 1.55, t, 'ring')
        if t > pp[1]: sign(d, 540, 1680, 'MY ADDRESS', min(1, pop(t, pp[1])), 70, RED, WHITE)
    else:
        # top: her in the kitchen with the phone, staring at the dark doorway; bottom: the closet door, glowing, ringing
        kitchen(d, 26, 60, 1054, 950, t, '3:12')
        c.cast(d, 'mia', 380, 930, s=0.95, la=-30, ra=-140, look=1, face=f, t=t, pj=True)
        closet(d, 600, 1120, 980, 1720, 0, hole=False, t=t)
        k = 0 if t < pp[0] else min(1, (t - pp[0]) / 0.4)
        ring_glow(d, 600, 1120, 980, 1720, t, k)
        if t > pp[0] and int(t * 3) % 2 == 0: starburst(d, 330, 1360, min(1, pop(t, pp[0])), 'RING!')
        if t > pp[1] and t < T['segs'][-1]['t1'] + 0.25:
            sign(d, 540, 1060, 'IN MY CLOSET', min(1, pop(t, pp[1])), 64, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .07), (0, .6), (0, .95), (1, .4), (1, .9), (2, .4), (2, .9), (3, .4), (3, .9), (4, .5), (4, .95), (5, .5), (6, .5), (6, .99)])
