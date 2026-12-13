"""The Caller on Line Two, Part 1 (comic style). Usage: make.py preview | render [--force]
Also holds the story's props (studio desk, phone, mug, mic, headphones, clock, ON AIR box, speech bubble); Parts 2 and 3 import them.
Background: assets/bg/radio_night.png, drawn by make_bg.py (points listed there)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['THE CALLER KNEW', "WHAT I'D DO NEXT"], 'FOLLOW FOR PART 2', 1640
HOOK_Y = 520  # keeps the hook above Mia's face so frame one shows her reacting
SCENES = [
    [('curious', 'I host the overnight show at a tiny radio station.'), ('curious', 'Nobody ever calls.')],
    [('creeped out', 'Last night at 3:15, line two lit up.')],
    [('nervous', 'A calm woman said, "In ten seconds, you\'ll spill your coffee."')],
    [('gasps', 'Then I knocked it over.')],
    [('creeped out', 'She kept going. "Now your headphones will crackle."'), ('creeped out', 'They did.')],
    [('scared', 'Then she said, "At 3:40, someone will knock on the studio door.'), ('scared', 'Don\'t open it."')],
    [('dramatic whisper', 'At 3:40, someone knocked.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
# background points (1080x1920 space, radio_night)
DESK = 1180                        # top of the desk
CLOCK = (250, 470, 92)             # clock centre and face radius
DOOR = (700, 520, 965, 1180)
ONAIR = (760, 395, 905, 470)
PHONE = (740, 1092, 960, 1180)     # desk phone, right side of the desk
MUG = (175, 1180)                  # bottom centre of the red mug, left side
MIA = (470, 1486, 1.9)             # Mia behind the desk: foot point and size (head at about y 850)
WIDE = ('radio_night', (540, 960), None, 1.05)

def panels(i, t, T):
    if i == 1: return [(TOP, 'radio_night', (330, 380), None, 2.4), (BOT, 'radio_night', (650, 1000), None, 1.4)]
    if i == 2: return [(ONE, 'radio_night', (610, 1000), None, 1.3)]
    if i == 3: return [(ONE, 'radio_night', (380, 1020), None, 1.55)]
    if i == 4: return [(ONE, 'radio_night', (480, 900), None, 1.45)]
    if i == 6: return [(TOP, 'radio_night', (830, 760), None, 1.9), (BOT, 'radio_night', (560, 1000), None, 1.4)]
    return [(ONE,) + WIDE]

def pops(i, T):
    g = T['segs']
    return [lambda: [0.55, g[1]['words'][0][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][6][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][4][0], g[0]['words'][7][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][7][0], g[1]['words'][0][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][0][0]],
            lambda: [g[0]['words'][1][0], g[0]['words'][3][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 0: return [(pp[0], 'splash')]
    if i == 1: return [(pp[1], 'beep'), (pp[1] + 0.5, 'beep')]
    if i == 3: return [(pp[0], 'splash')]
    if i == 4: return [(pp[1], 'whirr')]
    if i == 6: return [(pp[1] + 0.28 * k, 'step') for k in range(3)]
    return []

# ---------- helpers and props (Parts 2 and 3 import these) ----------
def scale(M): return (M(1000, 0)[0] - M(0, 0)[0]) / 1000

def clipped(d, box, fn):
    """Draw fn(layer_draw) on its own layer, cut to box, then lay it on the frame."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); r = fn(ImageDraw.Draw(lay))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return r

def headphones(d, p, s):
    """Big black studio headphones: band over the top of the head, cups over the ears (never over the face)."""
    hx, hy = p['head']; hr = 84 * s
    for wdt, col in ((22 * s, INK), (11 * s, (70, 72, 82))):
        d.arc([P(hx - hr * 1.12), P(hy - hr * 1.28), P(hx + hr * 1.12), P(hy + hr * 0.95)], 182, 358, fill=col, width=P(wdt))
    for sx in (-1, 1):
        cx = hx + sx * hr * 1.04
        rrect(d, cx - hr * 0.2, hy - hr * 0.36, cx + hr * 0.2, hy + hr * 0.36, r=hr * 0.16, fill=(52, 54, 64), w=6 * s)
        rrect(d, cx - hr * 0.08, hy - hr * 0.22, cx + hr * 0.08, hy + hr * 0.22, r=hr * 0.06, fill=(90, 92, 104), outline=None, w=0)
    return [(hx - hr * 1.04, hy), (hx + hr * 1.04, hy)]

def mia_desk(d, M, t, f, box=ONE, look=0, phone=False, lean=0, la=-10):
    """Mia behind the desk with her headphones, cut off at the desk top. phone: the handset at her right ear."""
    sc = scale(M); x, y = M(MIA[0], MIA[1]); s = MIA[2] * sc
    top = M(0, DESK)[1]
    def body(ld):
        p = c.cast(ld, 'mia', x, y, s=s, look=look, face=f, t=t, la=la, ra=150 if phone else 12, lean=lean)
        headphones(ld, p, s)
        if phone:
            hx, hy = p['rh']
            rrect(ld, hx - 14 * s, hy - 60 * s, hx + 14 * s, hy + 60 * s, r=14 * s, fill=(150, 154, 164), w=4 * s)
        return p
    p = clipped(d, (box[0], box[1], box[2], min(box[3], top)), body)
    if phone:  # coiled cord from the handset down her side to the phone
        hx, hy = p['rh']; px, py = M(PHONE[0] + 30, PHONE[1] + 40)
        pts = [(hx, hy + 60 * s)] + [(hx + (px - hx) * u + 8 * s * math.sin(u * 40), hy + 60 * s + (py - hy - 60 * s) * u) for u in [k / 14 for k in range(1, 15)]]
        line(d, pts, 4 * s, INK)
    return p

def desk_top(d, M):
    """The desk's top edge, redrawn over Mia's waist so she sits behind it."""
    x0, y0 = M(0, DESK - 10); x1, y1 = M(1080, DESK + 8)
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(226, 156, 92))

def mic(d, M, s_extra=1.0):
    """Microphone on a jointed arm, rising from the desk to the left of Mia's mouth."""
    sc = scale(M); k = sc * s_extra
    bx, by = M(250, DESK); jx, jy = M(160, 1090); mx, my = M(225, 990)
    for wdt, col in ((16 * k, INK), (8 * k, (120, 124, 136))): line(d, [(bx, by), (jx, jy), (mx, my)], wdt, col)
    rrect(d, mx - 30 * k, my - 62 * k, mx + 30 * k, my + 30 * k, r=28 * k, fill=(60, 62, 72), w=7 * k)
    for j in range(4): line(d, [(mx - 18 * k, my - 42 * k + j * 18 * k), (mx + 18 * k, my - 42 * k + j * 18 * k)], 3 * k, (130, 134, 146))

def mug(d, M, tip=0.0, spill=0.0):
    """The red coffee mug. tip 0..1: falls over to the right; spill 0..1: the puddle spreading on the desk."""
    sc = scale(M); bx, by = M(*MUG); w, h = 92 * sc, 112 * sc
    if spill > 0.02:  # puddle under the mug, then the drips over the desk edge
        pw = w * (0.6 + 2.2 * spill)
        d.ellipse([P(bx - pw * 0.2), P(by - 14 * sc), P(bx + pw), P(by + 10 * sc)], fill=(96, 56, 30), outline=INK, width=P(3 * sc))
        for j in range(3):
            dx = bx + pw * (0.2 + 0.25 * j); dl = 40 * sc * spill * (1 + j % 2)
            line(d, [(dx, by + 4 * sc), (dx, by + 4 * sc + dl)], 9 * sc, (96, 56, 30))
    a = math.radians(92 * min(1, tip)); px, py = bx + w / 2, by  # pivot: bottom-right corner; tips right and lies on its side on the desk
    def rot(x, y): return (px + (x - px) * math.cos(a) - (y - py) * math.sin(a), py + (x - px) * math.sin(a) + (y - py) * math.cos(a))
    body = [rot(bx - w / 2, by - h), rot(bx + w / 2, by - h), rot(bx + w / 2, by), rot(bx - w / 2, by)]
    hc = rot(bx - w / 2 - 14 * sc, by - h / 2)
    circ(d, hc[0], hc[1], 22 * sc, fill=None, outline=INK, w=12 * sc); circ(d, hc[0], hc[1], 22 * sc, fill=None, outline=(200, 46, 52), w=6 * sc)
    c.poly(d, body, (214, 52, 58), 6 * sc)
    tx, ty = rot(bx, by - h)
    if tip < 0.3: d.ellipse([P(tx - w * 0.42), P(ty - 8 * sc), P(tx + w * 0.42), P(ty + 8 * sc)], fill=(96, 56, 30))
    if 0.3 < tip < 1:  # coffee flying out of the mouth
        for j in range(4):
            ox, oy = rot(bx - w / 2 + j * w / 3, by - h - 30 * sc * tip)
            circ(d, ox + 20 * sc * j * tip, oy - 10 * sc * j, 9 * sc, fill=(110, 64, 34), w=3 * sc)

def desk_phone(d, M, t=0, ring=False, lifted=False, screen='LINE 2', lit=False):
    """Grey desk phone. ring: line 2 blinks orange. lit: line 2 steady orange (call in progress). screen: caller-ID text."""
    sc = scale(M); x0, y0 = M(PHONE[0], PHONE[1]); x1, y1 = M(PHONE[2], PHONE[3]); w = x1 - x0
    c.poly(d, [(x0 + w * 0.06, y0 + 16 * sc), (x1 - w * 0.06, y0 + 16 * sc), (x1, y1), (x0, y1)], (176, 180, 190), 6 * sc)
    rrect(d, x0 + w * 0.1, y0 + 32 * sc, x0 + w * 0.5, y0 + 62 * sc, r=4 * sc, fill=(170, 210, 160) if (ring or lit) else (110, 130, 110), w=4 * sc)
    if screen and (ring or lit): ctext(d, x0 + w * 0.3, y0 + 47 * sc, screen, 17 * sc, INK)
    for j in range(2):  # line buttons 1 and 2
        bx, by = x0 + w * (0.64 + j * 0.18), y0 + 47 * sc
        on = j == 1 and (lit or (ring and int(t * 4) % 2 == 0))
        if on:
            for r_, col in ((30, (150, 90, 40)), (24, (220, 140, 50))): circ(d, bx, by, r_ * sc, fill=col, outline=None, w=0)
        circ(d, bx, by, 14 * sc, fill=(255, 160, 50) if on else (96, 98, 108), w=4 * sc)
        ctext(d, bx, by + 28 * sc, str(j + 1), 15 * sc, INK)
    if not lifted:  # handset resting on top
        rrect(d, x0 + w * 0.02, y0 - 10 * sc, x1 - w * 0.02, y0 + 20 * sc, r=14 * sc, fill=(150, 154, 164), w=5 * sc)
    return (x0, y0, x1, y1)

def clock(d, M, hh, mm):
    """Hands on the wall clock."""
    sc = scale(M); cx, cy = M(CLOCK[0], CLOCK[1]); r = CLOCK[2] * sc
    for ang, ln, wd in (((hh % 12 + mm / 60) * 30, 0.5, 10), (mm * 6, 0.78, 7)):
        a = math.radians(ang); line(d, [(cx, cy), (cx + r * ln * math.sin(a), cy - r * ln * math.cos(a))], wd * sc, INK)
    circ(d, cx, cy, 8 * sc, fill=RED, outline=None, w=0)

def onair(d, M, on=True):
    sc = scale(M); x0, y0 = M(ONAIR[0], ONAIR[1]); x1, y1 = M(ONAIR[2], ONAIR[3])
    rrect(d, x0, y0, x1, y1, r=6 * sc, fill=(255, 64, 60) if on else (120, 36, 40), w=5 * sc)
    ctext(d, (x0 + x1) / 2, (y0 + y1) / 2, 'ON AIR', 34 * sc, WHITE if on else (200, 140, 140))

def bubble(d, x, y, lines, size, tail, k=1.0, col=WHITE):
    """Speech bubble centred at x,y with a tail pointing at tail (the phone)."""
    if k <= 0.05: return
    size *= k; w = max(c.ctw(l, size) for l in lines) / 2 + 30 * k; h = len(lines) * size * 0.6 + 22 * k
    c.poly(d, [(x - w * 0.15, y + h - 4), (x + w * 0.15, y + h - 4), tail], col, 6 * k)
    rrect(d, x - w, y - h, x + w, y + h, r=28 * k, fill=col, w=6 * k)
    d.rectangle([P(x - w * 0.15 + 4), P(y + h - 10 * k), P(x + w * 0.15 - 4), P(y + h - 2)], fill=col)
    for j, l in enumerate(lines): ctext(d, x, y + (j - (len(lines) - 1) / 2) * size * 1.12, l, size, INK)

def studio(d, M, t, f, box=ONE, clock_at=(3, 15), ring=False, lit=False, phone=False, tip=0.0, spill=0.0, look=0, on=True, la=-10, wall=True, cup=True):
    """The whole desk set-up in one go: clock, ON AIR, mic, Mia, desk edge, mug, phone; every prop cut to its panel.
    wall=False: close shots where the clock and ON AIR would sit under the caption. cup=False: shots where the mug would only peek in at the edge."""
    if wall: clipped(d, box, lambda ld: (clock(ld, M, *clock_at), onair(ld, M, on)))
    clipped(d, box, lambda ld: mic(ld, M))
    p = mia_desk(d, M, t, f, box=box, look=look, phone=phone, la=la)
    clipped(d, box, lambda ld: desk_top(ld, M))
    if cup: clipped(d, box, lambda ld: mug(ld, M, tip, spill))
    clipped(d, box, lambda ld: desk_phone(ld, M, t, ring=ring, lifted=phone, lit=lit))
    return p

def knocks(d, x0, y0, x1, y1, t, t0, n=3, k=0.75):
    """KNOCK starbursts on the door, one after another, each with a little shake."""
    for j in range(n):
        tj = t0 + j * 0.28
        if t > tj:
            sh = 6 * math.sin((t - tj) * 60) * max(0, 1 - (t - tj) * 3)
            starburst(d, x0 + (x1 - x0) * (0.15 + 0.35 * j) + sh, y0 + (y1 - y0) * (0.5 + 0.25 * (j % 2)), min(1, pop(t, tj)) * k, 'KNOCK')

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP[0]
    if i == 0:
        # sound-off hook: line 2 blinking, a bubble from the phone, and her mug tipping over as she jerks back
        tip = min(1, max(0, (t + 0.15) / 0.45)); spill = min(1, max(0, (t - 0.2) / 0.6))  # frame one: the mug already tipping
        studio(d, M, t + (0.5 if t < 0.2 else 0), 'o' if t < 1.8 else f, ring=True, tip=tip, spill=spill, look=1 if t < 1.8 else 0)
        px, py = M(PHONE[0] + 100, PHONE[1] - 20)
        bubble(d, 800, 960, ["YOU'LL SPILL", 'YOUR COFFEE'], 50, (px, py), min(1, pop(t, -0.3)))
        if t > pp[0]: starburst(d, M(*MUG)[0] + 60, M(*MUG)[1] - 150, min(1, pop(t, pp[0])) * 0.6, 'SPLASH')
        if t > pp[1]: sign(d, 300, 1420, '0 CALLS. EVER.', min(1, pop(t, pp[1])), 52, YEL, INK)
    elif i == 1:
        # top: the clock at 3:15; bottom: line 2 lights up while Mia looks over
        clock(d, M, 3, 15)
        if t > pp[0]: sign(d, 540, 860, '3:15 AM', min(1, pop(t, pp[0])), 60, (20, 20, 26), (255, 80, 60))
        M2 = c.MAP[1]; ring = t > pp[1]
        mia_desk(d, M2, t, f, box=BOT, look=1)
        clipped(d, BOT, lambda ld: desk_top(ld, M2))
        x0, y0, x1, y1 = clipped(d, BOT, lambda ld: desk_phone(ld, M2, t, ring=ring))
        if ring: starburst(d, (x0 + x1) / 2 + 40, y0 - 130, min(1, pop(t, pp[1])) * 0.65, 'RING!')
    elif i == 2:
        # she picks up line 2; the calm voice in a bubble
        studio(d, M, t, f, lit=True, phone=t > pp[0] - 0.1, look=1, wall=False, cup=False)
        px, py = M(PHONE[0] + 100, PHONE[1] - 10)
        if t > pp[1]: bubble(d, 790, 560, ['"IN TEN', 'SECONDS..."'], 50, (px, py - 60), min(1, pop(t, pp[1])))
        if t > pp[2]: bubble(d, 540, 1620, ["YOU'LL SPILL YOUR COFFEE"], 48, (px - 40, py + 70), min(1, pop(t, pp[2])), col=YEL)
    elif i == 3:
        # the mug goes over: coffee everywhere
        tip = min(1, max(0, (t - pp[0] + 0.15) / 0.3)); spill = min(1, max(0, (t - pp[0] - 0.1) / 0.7))
        studio(d, M, t, f, lit=True, phone=True, tip=tip, spill=spill, look=-1, wall=False)
        if t > pp[0]: starburst(d, M(*MUG)[0] + 110, M(*MUG)[1] - 240, min(1, pop(t, pp[0])) * 0.8, 'SPLASH')
    elif i == 4:
        # the headphones crackle on cue
        p = studio(d, M, t, f, lit=True, phone=True, tip=1, spill=1, wall=False, cup=False)
        px, py = M(PHONE[0] + 60, PHONE[1])
        if t > pp[0]: bubble(d, 540, 1520, ['"NOW YOUR HEADPHONES', 'WILL CRACKLE."'], 44, (min(1040, px), min(1840, py)), min(1, pop(t, pp[0])))
        if t > pp[1]:
            s = MIA[2] * scale(M); hx, hy = p['head']; hr = 84 * s
            for sx in (-1, 1):  # electric zigzags off both cups, pointing away from her face
                for j in range(3):
                    if int(t * 10 + j) % 2 == 0:
                        ax, ay = hx + sx * hr * 1.3, hy - hr * 0.4 + j * hr * 0.4
                        line(d, [(ax, ay), (ax + sx * 24 * s, ay - 14 * s), (ax + sx * 18 * s, ay + 8 * s), (ax + sx * 44 * s, ay - 4 * s)], 6 * s, YEL)
            starburst(d, min(860, hx + 300), max(470, hy - hr * 1.6), min(1, pop(t, pp[1])) * 0.8, 'CRACKLE')
        if t > pp[2]: sign(d, 300, 1700, 'THEY DID.', min(1, pop(t, pp[2])), 52, YEL, INK)
    elif i == 5:
        # the warning: a knock at 3:40; don't open the door
        studio(d, M, t, f, lit=True, phone=True, tip=1, spill=1, look=1)
        px, py = M(PHONE[0] + 100, PHONE[1] - 10)
        if t > pp[0]: bubble(d, 560, 1470, ['"AT 3:40, SOMEONE', 'WILL KNOCK..."'], 46, (px, py + 30), min(1, pop(t, pp[0])))
        if t > pp[1]:
            x0, y0 = M(DOOR[0], DOOR[1]); x1, y1 = M(DOOR[2], DOOR[3])
            sign(d, (x0 + x1) / 2 - 40, y0 - 90, "DON'T OPEN IT", min(1, pop(t, pp[1])), 50, RED, WHITE)
    else:
        # top: the door, ON AIR lit, the clock hand on 3:40 and the knocks; bottom: Mia frozen, staring at it
        onair(d, M)
        x0, y0 = M(DOOR[0], DOOR[1]); x1, y1 = M(DOOR[2], DOOR[3])
        if t > pp[0]: sign(d, 260, 880, '3:40 AM', min(1, pop(t, pp[0])), 60, (20, 20, 26), (255, 80, 60))
        knocks(d, max(120, x0), 300, min(960, x1), 760, t, pp[1], k=0.9)
        M2 = c.MAP[1]
        studio(d, M2, t, f, box=BOT, lit=True, phone=True, look=1, wall=False, cup=False)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .6), (1, .9), (2, .9), (3, .7), (4, .8), (5, .9), (6, .5), (6, .97)])
