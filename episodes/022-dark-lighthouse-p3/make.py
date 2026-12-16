"""The Dark Lighthouse, Part 3 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 3, ['WHY DAD TURNED', 'OFF THE LIGHT'], 'WOULD YOU TURN IT ON?', 1000
HOOK_Y = 640
SCENES = [
    [('nervous', 'So my father,'), ('nervous', 'missing 20 years,'), ('nervous', 'handed me the key to the light'), ('nervous', 'and let me choose who lived.')],
    [('determined', 'I turned it on.'), ('shocked', 'The beam hit the fog')],
    [('shocked', 'and the ship swung away from the rocks'), ('shocked', 'with feet to spare.'), ('nervous', 'It dropped anchor in the bay.')],
    [('dramatic whisper', "Dad didn't fight me."), ('dramatic whisper', 'He just smiled.'), ('dramatic whisper', '"Good. Now it has to stop."')],
    [('serious', 'Blue lights came out of the fog.'), ('serious', 'The Coast Guard boarded the ship'), ('serious', 'and walked the captain out in cuffs.')],
    [('warm', '"I didn\'t want it sunk, son.'), ('warm', 'I wanted it stopped till they caught up."')],
    [('dramatic whisper', '"20 years, I waited for him'), ('dramatic whisper', 'to sail past my light again."')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
CAP = (40, 52, 90)  # Hale's navy keeper's knit cap
FR = (30, 34, 44)   # the lantern's iron frame
GREY = (196, 196, 200)
DAD = dict(skin=(226, 180, 140), hair='bald', hair_col=GREY, shirt=(236, 226, 200), top='sweater', pants=(50, 54, 70), mustache=True)
CAPT = dict(skin=(214, 170, 132), hair='buzz', hair_col=(70, 60, 52), shirt=(30, 30, 38), top='sweater', pants=(26, 26, 32))  # black peacoat
GUARD = dict(skin=(190, 140, 104), hair='buzz', hair_col=(40, 32, 28), shirt=(40, 56, 96), top='shirt', pants=(36, 44, 70))
GLOW = (255, 226, 130)

def panels(i, t, T):
    return [[(ONE, 'lamp_room_night', (600, 1000))],
            [(ONE, 'lamp_room_night', (560, 1000))],
            [(ONE, 'lighthouse_night', (420, 900), None, 1.12)],
            [(ONE, 'lamp_room_night', (520, 1000))],
            [(TOP, 'lighthouse_night', (330, 1120), None, 1.3), (BOT, 'lighthouse_night', (300, 420), (6, 10, 30, 60))],
            [(ONE, 'lighthouse_gallery', (560, 1000))],
            [(ONE, 'lighthouse_gallery', (520, 1060))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[2]['words'][3][0], g[3]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][1][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][1][0], g[2]['words'][2][0]],
            lambda: [g[1]['words'][2][0], g[2]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][4][0], g[2]['words'][5][0]],
            lambda: [g[0]['t0'], g[1]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['words'][4][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'whirr'), (pp[1], 'whoosh')], 2: lambda: [(pp[0], 'whoosh')], 4: lambda: [(pp[0], 'beep')]}.get(i, list)()

# ---------- props ----------
def beanie(d, p, s=1.0):
    hx, top = p['head'][0], p['top']
    d.chord([P(hx - 84 * s), P(top - 40 * s), P(hx + 84 * s), P(top + 90 * s)], 180, 360, fill=CAP, outline=INK, width=P(6 * s))
    rrect(d, hx - 88 * s, top + 14 * s, hx + 88 * s, top + 44 * s, r=10, fill=(30, 40, 72), w=5 * s)
    for k in range(-3, 4): line(d, [(hx + k * 22 * s, top + 18 * s), (hx + k * 22 * s, top + 40 * s)], 3 * s, (60, 74, 120))

def beard(d, p, s=1.0, col=GREY):
    hx, hy = p['head']
    d.arc([P(hx - 70 * s), P(hy - 50 * s), P(hx + 70 * s), P(hy + 78 * s)], 10, 170, fill=col, width=P(26 * s))

def sleeves(d, x, y, s, p, shirt, skin):
    neck = (x, y - 280 * s)
    for sx, h in ((-40, p['lh']), (40, p['rh'])):
        p0 = (neck[0] + sx * s, neck[1] + 20 * s)
        line(d, [p0, h], 20 * s); line(d, [p0, h], 11 * s, shirt)
        circ(d, h[0], h[1], 13 * s, fill=skin, w=7 * s)

def man(d, x, y, s, t, look_, fc, la, ra, opts):
    p = c.guy(d, x, y, s=s, la=la, ra=ra, face=fc, look=look_, t=t, **opts)
    sleeves(d, x, y, s, p, opts['shirt'], opts['skin'])
    return p

def dad(d, x, y, s, t, fc='flat', la=-20, ra=20, look=0):
    p = man(d, x, y, s, t, look, fc, la, ra, DAD)
    beard(d, p, s); return p

def hale(d, x, y, s, t, f, **kw):
    p = c.cast(d, 'hale', x, y, s=s, face=f, t=t, **kw)
    sleeves(d, x, y, s, p, c.MSHIRT, c.SKIN); beanie(d, p, s); return p

_dummy = {}
def hand_of(x, y, s, ra, la=-20):
    """Where Hale's right hand lands for this pose (drawn once on a scratch canvas)."""
    k = (x, y, s, ra, la)
    if k not in _dummy:
        im = Image.new('RGBA', (c.W * c.S, c.H * c.S)); _dummy[k] = c.cast(ImageDraw.Draw(im), 'hale', x, y, s=s, la=la, ra=ra)['rh']
    return _dummy[k]

def ship(d, x, y, t, s=1.0, dirn=1, blue=0.0):
    """A dark freighter, bow to the right (dirn=-1: bow to the left), red side light, white mast light."""
    X = lambda v: x + v * s * dirn
    c.poly(d, [(X(-260), y - 70 * s), (X(230), y - 70 * s), (X(300), y - 120 * s), (X(250), y + 10 * s), (X(-230), y + 10 * s)], (58, 64, 80), 6 * s)
    line(d, [(X(-250), y - 50 * s), (X(250), y - 50 * s)], 8 * s, (190, 60, 50))
    a, b = sorted((X(-200), X(-60)))
    c.poly(d, [(a, y - 70 * s), (a, y - 170 * s), (b, y - 170 * s), (b, y - 70 * s)], (80, 86, 100), 5 * s)
    for k in range(3):
        u0, u1 = sorted((X(-186 + k * 42), X(-160 + k * 42)))
        rrect(d, u0, y - 150 * s, u1, y - 128 * s, r=3, fill=(250, 210, 120), w=2)
    line(d, [(X(60), y - 70 * s), (X(60), y - 250 * s)], 7 * s, INK)
    on = 0.6 + 0.4 * math.sin(t * 6)
    circ(d, X(60), y - 256 * s, 14 * s, fill=(255, 255, 240), w=3)
    circ(d, X(230), y - 86 * s, 14 * s, fill=(int(200 + 55 * on), 40, 40), w=3)

def fog_band(d, y, t, a=110, x0=-200, x1=1400):
    for k in range(6):
        x = x0 + (k * 260 + t * 40) % (x1 - x0)
        d.ellipse([P(x - 260), P(y - 50 + 14 * math.sin(k)), P(x + 260), P(y + 50)], fill=(170, 186, 200, a))

def mullions(d, M, y0=120, y1=1230):
    for bx in (270, 540, 810):
        (ax, ay), (bx2, by) = M(bx - 14, y0), M(bx + 14, y1)
        d.rectangle([P(ax), P(ay), P(bx2), P(by)], fill=FR)
    (ax, ay), (bx2, by) = M(0, 1230), M(1080, 1300)
    d.rectangle([P(ax), P(ay), P(bx2), P(by)], fill=FR)

def lens_glow(d, M, k, t):
    """The big lens lit: a warm halo and bright bands (background coords of lamp_room_night)."""
    if k <= 0.02: return
    cx, cy = M(720, 780)
    a = int(110 * k)
    # (ImageDraw replaces pixels on the overlay, so every translucent shape is drawn before the solid ones it sits under)
    for r, al in ((420, a // 3), (300, a // 2), (220, a)):
        d.ellipse([P(cx - r), P(cy - r * 1.4), P(cx + r), P(cy + r * 1.4)], fill=(255, 220, 120, al))
    for yy in (470, 545, 620, 700, 775, 855, 930, 1010, 1085):
        (x0, y0), (x1, y1) = M(560, yy - 18), M(880, yy + 18)
        d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(14), fill=(255, 236, 160, int(200 * k)))
    r = 64 * (0.8 + 0.2 * k); d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=(255, 250, 220))

def room_beam(d, M, k, t):
    """The beam leaving the lens through the left panes, into the fog."""
    if k <= 0.02: return
    cx, cy = M(720, 780)
    sw = 40 * math.sin(t * 0.8)
    d.polygon([(P(cx), P(cy - 40)), (P(cx), P(cy + 40)), (P(-60), P(cy + 260 + sw)), (P(-60), P(cy - 300 + sw))], fill=(255, 236, 160, int(80 * k)))

def lantern_on(d, M, k, t, beam=True, tower=(762, 472)):
    """Exterior: the lantern windows lit and the beam sweeping out over the bay (lighthouse_night coords)."""
    if k <= 0.02: return
    (x0, y0), (x1, y1) = M(697, 402), M(826, 543)
    if beam:
        cx, cy = M(*tower)
        sw = 70 * math.sin(t * 0.9)
        d.polygon([(P(cx), P(cy - 20)), (P(cx), P(cy + 20)), (P(-80), P(cy + 330 + sw)), (P(-80), P(cy - 220 + sw))], fill=(255, 236, 160, int(90 * k)))
    cx, cy = M(762, 472)
    d.ellipse([P(cx - 160), P(cy - 160), P(cx + 160), P(cy + 160)], fill=(255, 226, 130, int(60 * k)))
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(255, 226, 120, int(255 * k)))
    for bx in (738, 784):
        (a, b), (e, f) = M(bx - 3, 402), M(bx + 3, 543)
        d.rectangle([P(a), P(b), P(e), P(f)], fill=FR)

def gallery_lit(d, M, k):
    """The gallery view: the four big lantern panes glowing warm behind the men."""
    for x0, x1 in ((233, 398), (423, 588), (614, 778), (803, 967)):
        (a, b), (e, f) = M(x0, 318), M(x1, 950)
        d.rectangle([P(a), P(b), P(e), P(f)], fill=(255, 220, 120, int(150 * k)))
    cx, cy = M(600, 620)
    d.ellipse([P(cx - 150), P(cy - 150), P(cx + 150), P(cy + 150)], fill=(255, 245, 205))

def rocks(d, M):
    pts = [(300, 1240), (330, 1196), (360, 1214), (392, 1170), (420, 1200), (450, 1176), (482, 1236)]
    c.poly(d, [M(*p) for p in pts], (40, 42, 52), 5)

def lever(d, x, y, on):
    rrect(d, x - 40, y - 50, x + 40, y + 50, r=8, fill=(150, 112, 58), w=6)
    a = math.radians(-40 if on else 40)
    ex, ey = x + 70 * math.sin(a), y - 70 * math.cos(a) * (1 if on else -1)
    line(d, [(x, y), (ex, ey)], 12)
    circ(d, ex, ey, 14, fill=RED, w=5)

def key(d, x, y, k, s=1.0):
    if k <= 0.05: return
    s *= k
    circ(d, x, y, 34 * s, fill=(214, 168, 70), w=7 * s); circ(d, x, y, 13 * s, fill=(60, 50, 40), w=4 * s)
    line(d, [(x + 30 * s, y), (x + 150 * s, y)], 18 * s); line(d, [(x + 30 * s, y), (x + 150 * s, y)], 9 * s, (214, 168, 70))
    for dx in (110, 140): line(d, [(x + dx * s, y), (x + dx * s, y + 30 * s)], 12 * s, (214, 168, 70))

def patrol(d, x, y, t, s=1.0):
    """A small Coast Guard boat: white hull, orange band, a flashing blue light on the cabin."""
    on = math.sin(t * 14) > 0
    if on: d.ellipse([P(x - 15 * s - 90 * s), P(y - 206 * s), P(x - 15 * s + 90 * s), P(y - 26 * s)], fill=(90, 160, 255, 70))
    c.poly(d, [(x - 150 * s, y - 40 * s), (x + 170 * s, y - 40 * s), (x + 120 * s, y + 20 * s), (x - 140 * s, y + 20 * s)], (232, 232, 236), 5 * s)
    line(d, [(x - 140 * s, y - 18 * s), (x + 150 * s, y - 18 * s)], 10 * s, (232, 110, 40))
    c.poly(d, [(x - 70 * s, y - 40 * s), (x - 70 * s, y - 100 * s), (x + 40 * s, y - 100 * s), (x + 60 * s, y - 40 * s)], (220, 222, 228), 5 * s)
    circ(d, x - 15 * s, y - 116 * s, 16 * s, fill=(90, 160, 255) if on else (40, 60, 120), w=4)

def blue_wash(d, t, box, a=40):
    if math.sin(t * 14) > 0: d.rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=(70, 130, 255, a))

def cuffs(d, p, s):
    (ax, ay), (bx, by) = p['lh'], p['rh']
    mx, my = (ax + bx) / 2, (ay + by) / 2
    for hx, hy in (p['lh'], p['rh']): circ(d, hx, hy, 18 * s, fill=None, outline=(200, 206, 216), w=7 * s)
    line(d, [(ax, ay), (mx, my + 8 * s), (bx, by)], 4 * s, (200, 206, 216))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP
    if i == 0:
        # frame one: the dark lamp, the ship's lights right outside, and Dad pressing the lamp key into Hale's hand
        fog_band(d, M[0](0, 1150)[1], t, 70)
        ship(d, *M[0](230, 1120), t, 0.6)
        mullions(d, M[0])
        hp = hale(d, 300, 1740, 1.3, t + 0.5, f, la=-20, ra=60, look=1)  # +0.5: no blink on frame one
        dad(d, 790, 1720, 1.3, t + 0.5, 'flat', la=-60, ra=20, look=-1)
        kx, ky = hp['rh']
        key(d, kx + 10, ky - 10, 1.0)
        sign(d, 790, 930, 'THE SHIP IS CLOSE', min(1, pop(t, 0.05)), 46, (40, 44, 60), WHITE)
        if t > pp[0]: sign(d, 330, 1020, 'THE KEY', min(1, pop(t, pp[0])), 50, (60, 44, 30), YEL)
        if t > pp[1]: starburst(d, 560, 640, min(1, pop(t, pp[1])), 'WHO LIVES?', RED)
    elif i == 1:
        # the switch thrown: the lens flares and a beam cuts out through the glass into the fog
        on = t > pp[0]
        k = min(1, pop(t, pp[0], 0.5)) if on else 0
        fog_band(d, M[0](0, 1150)[1], t, 60)
        if t > pp[1]: room_beam(d, M[0], min(1, pop(t, pp[1], 0.4)), t)
        lens_glow(d, M[0], k, t)
        mullions(d, M[0])
        lx, ly = hand_of(330, 1740, 1.3, 70)
        line(d, [(lx + 30, ly + 40), (lx + 30, 1730)], 16); line(d, [(lx - 20, 1730), (lx + 80, 1730)], 14)  # the switch post
        lever(d, lx + 30, ly, on)
        hale(d, 330, 1740, 1.3, t, f, la=-20, ra=70, look=1)
        dad(d, 830, 1720, 1.3, t, 'flat', la=-20, ra=20, look=-1)
        if on: starburst(d, 300, 640, min(1, pop(t, pp[0])), 'CLUNK!', YEL)
    elif i == 2:
        # outside: the lit tower, the beam on the fog, the ship turning off the rocks and anchoring
        fog_band(d, M[0](0, 1060)[1], t, 60)
        lantern_on(d, M[0], 1, t)
        rocks(d, M[0])
        u = min(1, t / max(0.4, pp[0]))
        turned = t > pp[0]
        sx = 380 - 40 * u if not turned else 340 - 150 * min(1, (t - pp[0]) / 1.6)
        ship(d, *M[0](sx, 1196), t, 0.75, 1 if not turned else -1)
        if turned: starburst(d, 300, 720, min(1, pop(t, pp[0])), 'HARD TO PORT!', YEL)
        if t > pp[1]: sign(d, 760, 1500, 'FEET TO SPARE', min(1, pop(t, pp[1])), 50, (40, 44, 60), WHITE)
        if t > pp[2]: sign(d, 300, 1640, 'ANCHOR DOWN', min(1, pop(t, pp[2])), 50, (60, 44, 30), YEL)
    elif i == 3:
        # inside, lit: Dad doesn't move for the switch. He smiles.
        fog_band(d, M[0](0, 1150)[1], t, 60)
        room_beam(d, M[0], 1, t)
        lens_glow(d, M[0], 1, t)
        ship(d, *M[0](180, 1170), t, 0.6, -1)
        mullions(d, M[0])
        hale(d, 260, 1740, 1.3, t, f, la=-20, ra=20, look=1)
        smiling = t > pp[0]
        dad(d, 790, 1720, 1.35, t, 'smile' if smiling else 'flat', la=-20, ra=20, look=-1)
        if t > pp[1]: starburst(d, 300, 900, min(1, pop(t, pp[1])), 'STOP?!', YEL)
    elif i == 4:
        # top: the anchored ship in the beam, blue lights coming out of the fog. bottom: the captain walked off in cuffs
        blue_wash(d, t, TOP, 30); blue_wash(d, t, BOT, 34)
        fog_band(d, M[0](0, 1080)[1], t, 60)
        lantern_on(d, M[0], 1, t)
        ship(d, *M[0](230, 1150), t, 0.8, -1)
        u = min(1, t / max(0.5, pp[1]))
        patrol(d, *M[0](-60 + 220 * u, 1210), t, 0.7)
        if t > pp[0]: starburst(d, 520, 820, min(1, pop(t, pp[0])), 'COAST GUARD', (120, 180, 255))
        # bottom: on deck. the hull rail, the officer, the captain (buzz cut, black peacoat), hands cuffed
        x0, y0, x1, y1 = BOT
        c.poly(d, [(x0, 1560), (x1, 1560), (x1, y1), (x0, y1)], (52, 58, 72), 0, outline=None)
        line(d, [(x0, 1560), (x1, 1560)], 10, (40, 44, 56))
        line(d, [(x0, 1340), (x1, 1340)], 9, (150, 154, 166))
        for px in range(60, 1060, 120): line(d, [(px, 1340), (px, 1560)], 7, (150, 154, 166))
        walk = min(1, max(0, t - pp[1]) / 1.4)
        cx = 640 - 220 * walk
        stride = 10 * math.sin(t * 7) if 0 < walk < 1 else 0
        man(d, cx + 200, 1800, 1.15, t, -1, 'flat', -20, -60, GUARD)
        cap = c.guy(d, cx, 1800, s=1.2, la=25, ra=-25, ll=-6 + stride, rl=6 - stride, face='annoyed', look=-1, t=t, **CAPT)
        sleeves(d, cx, 1800, 1.2, cap, CAPT['shirt'], CAPT['skin'])
        if t > pp[2]: cuffs(d, cap, 1.2)
        sign(d, 300, 1120, 'THE CAPTAIN', min(1, pop(t, pp[1])) if t > pp[1] else 0, 48, RED, WHITE)
    elif i == 5:
        # out on the gallery under the lit lantern: Dad, warm now, a hand on his son's shoulder
        gallery_lit(d, M[0], 1)
        ship(d, *M[0](110, 1092), t, 0.32, -1)
        hp = hale(d, 330, 1760, 1.3, t, 'worried', la=-20, ra=20, look=1)
        dad(d, 720, 1740, 1.35, t, 'smile', la=-110, ra=20, look=-1)
    else:
        # Dad at the rail, the captain's ship in the beam: twenty years of waiting for one ship
        blue_wash(d, t, ONE, 18)
        gallery_lit(d, M[0], 1)
        ship(d, *M[0](120, 1090), t, 0.32, -1)
        patrol(d, *M[0](40, 1104), t, 0.22)
        dad(d, 600, 1760, 1.5, t, 'flat', la=-20, ra=20, look=-1)
        if pp[0] < t < g[-1]['t1'] + 0.3: sign(d, 230, 870, 'HIS SHIP', min(1, pop(t, pp[0])), 50, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .3), (0, .9), (1, .3), (1, .9), (2, .4), (2, .95), (3, .5), (3, .95), (4, .3), (4, .95), (5, .5), (5, .95), (6, .5), (6, .99)])
