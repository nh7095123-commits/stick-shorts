"""The Camera on My Window, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageChops, ImageOps, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, girl, guy, circ, rrect, line, ctext, starburst, wall_cam, rec, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ["HE WASN'T WATCHING", 'ME...'], 'FOLLOW FOR PART 3', 440  # card up high, clear of the figure
SCENES = [
    [('determined', 'So my neighbor was staring at my house at 2 A.M.'), ('determined', "I'd had enough.")],
    [('dramatic', 'I marched over and pounded on his door.')],
    [('dramatic', 'He opened it, looked at me, and said:'), ('serious, low voice', '"Finally. You need to see this."')],
    [('confused', 'He turned his laptop around.')],
    [('confused', 'Every night at 2 A.M.,'), ('confused', 'a tall figure in a long coat and a hat'), ('confused', 'climbs up to my balcony and squeezes into my attic vent.')],
    [('gasps', "He wasn't watching me."), ('gasps', 'He was watching my attic.')],
    [('dramatic whisper', 'That night I went up with a flashlight.')],
    [('dramatic whisper', 'Behind a beam stood a tall figure'), ('dramatic whisper', 'in a trench coat and a fedora,'), ('creeped out', 'with its back to me.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
DOOR = (410, 100, 930, 1180)  # his door slab in his_door_night.png (1080x1920 space)
GLASS = [(575, 357), (957, 315), (957, 649), (575, 674)]  # his upstairs window in neighbor_night.png
BAL_Y, BAL_X, WALL_X = 655, (205, 412), 402  # her balcony floor, balcony ends, the wall he climbs (street.png)
VENT_BOX = (276, 548, 324, 590)  # her attic vent, just above the balcony; its louvred cover hangs from the top and swings
VENT = ((VENT_BOX[0] + VENT_BOX[2]) / 2, (VENT_BOX[1] + VENT_BOX[3]) / 2)  # what the red circle marks
NIGHT = (0, 0, 25, 120)
HAND = (403, 1354)  # girl(230, 1660, s=1.15, ra=100)'s right hand


def beam(d, o, tgt, r=170):
    """Torch light: a soft warm cone from o that widens to a round spot of radius r at tgt."""
    dx, dy = tgt[0] - o[0], tgt[1] - o[1]; n = math.hypot(dx, dy); px, py = -dy / n * r, dx / n * r
    m = Image.new('L', d._image.size, 0); md = ImageDraw.Draw(m)  # drawn as a mask: RGBA drawing on a clear layer would darken it
    for k_, a in ((1.0, 60), (0.7, 100)):
        md.polygon([(P(o[0]), P(o[1])), (P(tgt[0] + px * k_), P(tgt[1] + py * k_)), (P(tgt[0] - px * k_), P(tgt[1] - py * k_))], fill=a)
        md.ellipse([P(tgt[0] - r * k_), P(tgt[1] - r * k_), P(tgt[0] + r * k_), P(tgt[1] + r * k_)], fill=a)
    lay = Image.new('RGBA', m.size, (255, 236, 160, 0)); lay.putalpha(m); d._image.alpha_composite(lay)

def torch(d, h):
    rrect(d, h[0] - 4, h[1] - 18, h[0] + 52, h[1] + 18, r=6, fill=(60, 60, 70), w=5)
    circ(d, h[0], h[1], 13.8, fill=WHITE, w=8)


def panels(i, t, T):
    if i == 0: return [(TOP, 'neighbor_night', (770, 490)), (BOT, 'bedroom', (500, 1000))]
    if i in (1, 2): return [(ONE, 'his_door_night', (620, 900))]
    if i in (3, 4): return [(ONE, 'speed', (30, 30, 50), (45, 45, 70))]
    if i == 5: return [(TOP, 'speed', (22, 22, 34), (34, 34, 52)), (BOT, 'his_door_night', (560, 1000))]
    return [(ONE, 'attic_night', (432, 900), NIGHT if i == 6 else (0, 0, 20, 160))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']], lambda: [g[0]['words'][4][0], g[0]['words'][7][0]], lambda: [g[0]['words'][1][0], g[1]['t0']],
            lambda: [g[0]['words'][1][0]], lambda: [g[1]['words'][1][0]], lambda: [g[0]['t0'], g[1]['words'][4][0]],
            lambda: [g[0]['words'][6][0]], lambda: [g[0]['words'][6][0], g[1]['words'][6][0], g[2]['words'][2][0], g[-1]['t1'] + 0.35]][i]()


# ---------- his window (same drawing as part 1: lit, his silhouette staring) ----------
def his_window(d, M, t, eyes=True):
    Q = [M(*p) for p in GLASS]
    def qp(u, v):
        top = (Q[0][0] + (Q[1][0] - Q[0][0]) * u, Q[0][1] + (Q[1][1] - Q[0][1]) * u)
        bot = (Q[3][0] + (Q[2][0] - Q[3][0]) * u, Q[3][1] + (Q[2][1] - Q[3][1]) * u)
        return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)
    c.poly(d, Q, (255, 226, 152), outline=None)
    c.poly(d, [qp(0.1, 0), qp(0.9, 0), qp(0.75, 1), qp(0.25, 1)], (255, 238, 190), outline=None)
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0))
    hx, hy = qp(0.31, 0.32); sc = (qp(0, 1)[1] - qp(0, 0)[1]) / 470
    guy(ImageDraw.Draw(lay), hx, hy + 347 * sc, s=sc, la=-6, ra=6, face='flat', t=1.0)
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon([(P(x), P(y)) for x, y in Q], fill=255)
    sil = Image.new('RGBA', lay.size, (34, 26, 38, 255)); sil.putalpha(ImageChops.multiply(lay.getchannel('A'), mask).point(lambda v: int(v * 0.95)))
    d._image.alpha_composite(sil)
    if eyes and int(t * 1.3) % 4 != 3:
        for sx in (-28, 28): circ(d, hx + sx * sc, hy + 2 * sc, 8.8 * sc, fill=(255, 250, 230), outline=None, w=0)
    for side in (0, 1):
        f = (lambda u: u) if side == 0 else (lambda u: 1 - u)
        c.poly(d, [qp(f(0), 0), qp(f(0.2), 0), qp(f(0.13), 0.32), qp(f(0.07), 0.56), qp(f(0.13), 1), qp(f(0), 1)], (236, 160, 84), 4)
        line(d, [qp(f(0.0), 0.56), qp(f(0.09), 0.56)], 7, (190, 110, 50))
    line(d, [qp(0.51, 0), qp(0.51, 1)], 14, (96, 100, 116))
    c.poly(d, Q, None, 6)


# ---------- his security footage of her house: grainy black and white ----------
_foot = {}
def footage(crop, w, h):
    """Grey, grainy still of street.png (her house) cropped to crop=(x0, y0, x1, y1), sized w x h (supersampled), 3 grain variants."""
    key = (crop, int(w), int(h))
    if key not in _foot:
        b = Image.open(c.BG + 'street.png').convert('L').resize((c.W, c.H), Image.LANCZOS).crop(crop)
        b = ImageOps.autocontrast(b, cutoff=2).point(lambda v: int(30 + v * 0.75)).resize((P(w), P(h)), Image.BILINEAR)
        dr = ImageDraw.Draw(b); sx = P(w) / (crop[2] - crop[0])
        def m(x, y): return ((x - crop[0]) * sx, (y - crop[1]) * sx)
        W_ = max(2, int(5 * sx))
        (bx0, by), (bx1, _) = m(BAL_X[0], BAL_Y), m(BAL_X[1], BAL_Y)
        dr.rectangle([bx0, by, bx1, by + 12 * sx], fill=110, outline=60, width=W_)  # balcony floor
        dr.line([(bx0, by - 36 * sx), (bx1, by - 36 * sx)], fill=150, width=W_)  # railing
        for k in range(int((bx1 - bx0) / (16 * sx)) + 1):
            x_ = bx0 + k * 16 * sx; dr.line([(x_, by - 36 * sx), (x_, by)], fill=140, width=max(1, int(3 * sx)))
        rnd = random.Random(4); out = []
        for k in range(3):
            n = Image.effect_noise(b.size, 40).point(lambda v: v - 128 + 128)
            g = ImageChops.add(ImageChops.multiply(b, Image.new('L', b.size, 235)), n.point(lambda v: max(0, v - 118)), 1.0, 0)
            sl = ImageDraw.Draw(g)
            for y in range(0, g.height, P(6)): sl.line([(0, y), (g.width, y)], fill=0, width=1)
            out.append(Image.merge('RGBA', (g, g, g, Image.new('L', g.size, 255))))
        _foot[key] = out
    return _foot[key]

def paste_footage(d, box, crop, t, hold=False):
    x0, y0, x1, y1 = box
    im = footage(crop, x1 - x0, y1 - y0)[0 if hold else int(t * 12) % 3]
    d._image.alpha_composite(im, (P(x0), P(y0)))
    s = (x1 - x0) / (crop[2] - crop[0])
    return lambda x, y: (x0 + (x - crop[0]) * s, y0 + (y - crop[1]) * s), s

def vent(d, Mf, s, k):
    """Her attic vent in camera grey. k = how far the cover has swung out (0 shut, 1 wide); it is never propped open."""
    (x0, y0), (x1, y1) = Mf(VENT_BOX[0], VENT_BOX[1]), Mf(VENT_BOX[2], VENT_BOX[3])
    rrect(d, x0 - 5 * s, y0 - 5 * s, x1 + 5 * s, y1 + 5 * s, r=2, fill=(92, 92, 92), outline=(50, 50, 50), w=3 * s)  # frame
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(14, 14, 14))  # the dark hole behind the cover
    h = (y1 - y0) * math.cos(k * math.radians(80)); lift = (y1 - y0) * math.sin(k * math.radians(80)) * 0.35
    cy0, cy1 = y0 - lift, y0 - lift + h  # hinged at the top: swinging out, it foreshortens and rises toward us
    if cy1 - cy0 > 1:
        d.rectangle([P(x0 - 2 * s), P(cy0), P(x1 + 2 * s), P(cy1)], fill=(150, 150, 150), outline=(60, 60, 60), width=P(2 * s))
        for j in range(1, 5):  # louvres
            yy = cy0 + (cy1 - cy0) * j / 5; d.line([(P(x0 + 3 * s), P(yy)), (P(x1 - 3 * s), P(yy))], fill=(90, 90, 90), width=P(2 * s))

def figure(d, x, y, s, t, a=1.0, climb=None):
    """The intruder on camera: a tall, lumpy shape in a long coat, collar up, hat low, no face. (x, y) = feet.
    climb: None standing; else 0..1 through one reach, seen from behind on the wall, arms and knees taking turns."""
    if a <= 0.02: return
    col = (18, 18, 20, int(245 * a)); wob = math.sin(t * 7) * 4 * s if climb is None else 0
    def q(px, py): return (x + px * s + wob * (-py / 110), y + py * s)
    if climb is None:
        for lx in (-9, 9): line(d, [q(lx, -14), q(lx, 0)], 6 * s, col)
    else:
        sw = math.sin(climb * 2 * math.pi)
        for lx, k in ((-9, sw), (9, -sw)):  # legs: one knee up, one pushing down
            knee = q(lx * 1.6, -14 - 12 * max(0, k)); foot = q(lx * 1.2, -2 - 26 * max(0, k))
            line(d, [q(lx, -20), knee, foot], 6 * s, col)
        for sx_, k in ((-1, sw), (1, -sw)):  # arms: one reaching high, the other gripping lower
            sh = q(sx_ * 17, -90); el = q(sx_ * 30, -112 - 14 * max(0, k)); hd = q(sx_ * 24, -140 - 26 * max(0, k))
            line(d, [sh, el, hd], 6 * s, col); circ(d, hd[0], hd[1], 4.5 * s, fill=col, outline=None, w=0)
    coat = [(-16, -92), (-22, -74), (-17, -62), (-25, -44), (-20, -30), (-26, -12),  # bumpy sides: odd lumps under the coat
            (26, -12), (21, -30), (27, -46), (18, -62), (23, -76), (16, -92)]
    c.poly(d, [q(*p) for p in coat], col, outline=None)
    c.poly(d, [q(-16, -92), q(-12, -110), q(-2, -96)], col, outline=None)  # collar up
    c.poly(d, [q(16, -92), q(12, -110), q(2, -96)], col, outline=None)
    d.ellipse([P(q(-24, -112)[0]), P(q(0, -116)[1]), P(q(24, -112)[0]), P(q(0, -106)[1])], fill=col)  # brim
    rrect(d, *q(-13, -132), *q(13, -110), r=4 * s, fill=col, outline=None, w=0)  # crown

def laptop(d, cx, cy, sw, sh, k, t, crop, show=lambda M, s, dd: None):
    """His laptop seen from the front. k<0: we see the back of the lid; k>0: the screen. |k| squashes it while it turns."""
    a = abs(k); w = sw * max(a, 0.02)
    by = cy + sh / 2 + 22
    c.poly(d, [(cx - sw * 0.5, by), (cx + sw * 0.5, by), (cx + sw * 0.6, by + 90), (cx - sw * 0.6, by + 90)], (196, 200, 210), 8)  # keyboard deck
    for r_ in range(3):
        y_ = by + 18 + r_ * 22; u = (y_ - by) / 90
        line(d, [(cx - sw * (0.44 + 0.1 * u), y_), (cx + sw * (0.44 + 0.1 * u), y_)], 10, (120, 124, 136))
    rrect(d, cx - sw * 0.12, by + 76 - 4, cx + sw * 0.12, by + 86, r=4, fill=(160, 164, 176), w=4)
    rrect(d, cx - w / 2 - 22, cy - sh / 2 - 22, cx + w / 2 + 22, cy + sh / 2 + 22, r=22, fill=(186, 190, 200), w=8)
    if k < 0:
        circ(d, cx, cy, 40 * a, fill=(190, 194, 204), outline=None, w=0)
        return
    if a > 0.97:
        box = (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2)
        M, s = paste_footage(d, box, crop, t)
        lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0))
        show(M, s, ImageDraw.Draw(lay))  # drawn on its own layer, then cut to the screen: nothing hangs off the laptop
        mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(v) for v in box], fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel('A'), mask)); d._image.alpha_composite(lay)
        rec(d, cx - sw / 2 + 30, cy - sh / 2 + 34, t, start=(2, 0, 3))
    else:
        rrect(d, cx - w / 2, cy - sh / 2, cx + w / 2, cy + sh / 2, r=4, fill=(70, 70, 76), outline=None, w=0)

def open_door(d, M, k, box=None):
    """His door swinging open: a warm hallway inside, the slab folding to the right. box: clip to that panel."""
    if box:
        lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); open_door(ImageDraw.Draw(lay), M, k)
        m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).rectangle([P(v) for v in box], fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel('A'), m)); d._image.alpha_composite(lay); return
    x0, y0 = M(*DOOR[:2]); x1, y1 = M(*DOOR[2:])
    rrect(d, x0, y0, x1, y1, r=2, fill=(250, 214, 150), w=8)
    c.poly(d, [(x0, y1 - 300), (x1, y1 - 300), (x1, y1), (x0, y1)], (196, 150, 104), outline=None)  # hall floor
    sw = (x1 - x0) * (1 - 0.82 * k)
    c.poly(d, [(x1 - sw, y0 + 30 * k), (x1, y0), (x1, y1), (x1 - sw, y1 - 30 * k)], (44, 46, 54), 8)
    line(d, [(x1 - sw + 30, (y0 + y1) / 2 - 80), (x1 - sw + 30, (y0 + y1) / 2 + 80)], 8, (160, 160, 170))


def scene(d, i, t, T):
    g, pp, f, M = T['segs'], pops(i, T), face(T, t), c.MAP
    if i == 0:
        for j, (bx, by) in enumerate(((640, 800), (900, 800))): wall_cam(d, *M[0](bx, by), 1.7, t + j, face=-1)
        his_window(d, M[0], t)
        sign(d, 250, 900, '2:00 AM', 1, 50, INK, (255, 80, 80))
        stomp = abs(math.sin(t * 9)) * 22
        girl(d, 300, 1700 - stomp * 0.4, s=1.05, la=-35, ra=35, ll=-6 - stomp * 0.4, rl=6, look=1, face=f, t=t, pj=True)  # stamping her foot
        starburst(d, 780, 1330, min(1, pop(t, pp[0])), 'GRRR!', (255, 150, 90))
    elif i == 1:
        walk = min(1, t / max(0.1, pp[0] - 0.1))
        sw = math.sin(t * 14) * 22 if walk < 1 else 0
        knock = t > pp[0] and int((t - pp[0]) * 7) % 2 == 0
        p = girl(d, -60 + 400 * walk, 1640, s=1.25, la=-15 - sw, ra=(120 if knock else 95) if walk >= 1 else 15 + sw,
                 ll=-6 + sw, rl=6 - sw, look=1, face=f, t=t, pj=True)
        starburst(d, 620, 900, min(1, pop(t, pp[0])), 'BANG!')
        starburst(d, 800, 1150, min(1, pop(t, pp[1])) * 0.9, 'BANG!', (255, 150, 90))
    elif i == 2:
        k = min(1, pop(t, pp[0], 0.5))
        open_door(d, M[0], k)
        if k > 0.3:
            guy(d, 670, 1500, s=1.25, la=-15 if t < pp[1] else -60, ra=15, look=-1, face='flat', t=t)  # Mr. Hale, stern
        girl(d, 230, 1640, s=1.2, la=-20, ra=20, look=1, face=f, t=t, pj=True)
    elif i == 3:
        turn = min(1, max(0, (t - pp[0]) / 0.7))
        laptop(d, 540, 860, 760, 480, -math.cos(math.pi * turn) if turn < 1 else 1, t, (20, 430, 700, 860))
        girl(d, 540, 1720, s=1.0, la=-30, ra=30, look=0, face=f, t=t, pj=True)  # she leans in to look
        if turn >= 1: starburst(d, 860, 1420, min(1, pop(t, pp[0] + 0.7)) * 0.7, '?!', YEL)
    elif i == 4:
        g1, g2 = g[1], g[2]
        def show(Mf, s, dd):
            climb = min(1, max(0, (t - g2['t0']) / (g2['t1'] - g2['t0']))) if t >= g2['t0'] else 0
            # the vent cover: shut, swings out as he reaches it, then falls shut behind him (with a small bounce)
            vk = 0 if climb < 0.8 else min(1, (climb - 0.8) / 0.04) if climb < 0.95 else max(0, 1 - (climb - 0.95) / 0.04) if climb < 0.99 else 0
            if t > g2['t1']: vk = max(0, 0.18 * math.sin((t - g2['t1']) * 14) * math.exp(-(t - g2['t1']) * 4))
            vent(dd, Mf, s, vk)
            if t < pp[0] or climb >= 0.95: return
            a = min(1, (t - pp[0]) / 0.3)
            fs = s * 0.7
            if climb < 0.55:  # scaling the wall hand over hand: 5 pulls, each a burst then a pause
                steps = 5; k = climb / 0.55 * steps; j = int(min(k, steps - 1e-6)); f_ = k - j
                u = (j + (1 - math.cos(math.pi * min(1, f_ * 1.6))) / 2) / steps
                figure(dd, *Mf(WALL_X, 850 - (850 - (BAL_Y + 70)) * u), fs, t, a, climb=f_)
            elif climb < 0.7:  # one leg over the rail, then down onto the balcony
                u = (climb - 0.55) / 0.15
                figure(dd, *Mf(WALL_X - 24 * u, BAL_Y + 70 * (1 - u) - 24 * math.sin(math.pi * u)), fs, t, a, climb=0.25 if u < 0.6 else None)
            elif climb < 0.8:  # across the balcony to stand under the vent
                u = (climb - 0.7) / 0.1
                figure(dd, *Mf(WALL_X - 24 - (WALL_X - 24 - VENT[0]) * u, BAL_Y), fs, t, a)
            else:  # reaches up and squeezes in: rises and vanishes into the hole
                u = (climb - 0.8) / 0.15
                figure(dd, *Mf(VENT[0], BAL_Y - 50 * u), fs, t, a * (1 - u), climb=u * 3 % 1)
        girl(d, 540, 1720, s=1.0, la=-30, ra=30, look=0, face=f, t=t, pj=True)
        laptop(d, 540, 900, 820, 520, 1, t, (20, 430, 700, 860), show)
    elif i == 5:
        Mf, s = paste_footage(d, (26, 60, 1054, 1000), (90, 380, 590, 837), t, hold=True)
        rec(d, 70, 330, t, start=(2, 0, 3))
        vent(d, Mf, s, 0)
        vx, vy = Mf(*VENT)
        k = min(1, pop(t, pp[1], 0.35))
        if k > 0.05:
            for r, wd in ((105, 12),):
                d.arc([P(vx - r * k), P(vy - r * 0.8 * k), P(vx + r * k), P(vy + r * 0.8 * k)], -80, 300, fill=(230, 30, 40), width=P(wd))
            line(d, [(vx + 300, vy + 230), (vx + 120, vy + 90)], 12, (230, 30, 40))
            line(d, [(vx + 120, vy + 90), (vx + 170, vy + 100)], 12, (230, 30, 40)); line(d, [(vx + 120, vy + 90), (vx + 130, vy + 140)], 12, (230, 30, 40))
        open_door(d, M[1], 1, BOT)
        guy(d, 690, 1700, s=0.95, la=-20, ra=20, look=-1, face='flat', t=t)
        girl(d, 300, 1700, s=0.95, la=-30, ra=30, look=1, face=f, t=t, pj=True)
    elif i == 6:
        hx, hy = HAND  # her hand with the torch
        on = t > pp[0]
        if on:  # beam from the torch into the dark room, behind her: it never crosses her face
            sweep = math.sin((t - pp[0]) * 2.2) * 60
            beam(d, (hx + 40, hy), (720 + sweep, 760))
        p = girl(d, 230, 1660, s=1.15, la=-20, ra=100, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])
        if on: starburst(d, 820, 1420, min(1, pop(t, pp[0])) * 0.7, 'CLICK!')
    else:  # the torch finds a tall figure behind a roof beam, its back to her. Cut before it turns.
        hx, hy = HAND
        k = min(1, max(0, (t - pp[0] + 0.6) / 0.6))  # the beam swings across and lands on it
        tgt = (560 + 120 * k, 1250)
        beam(d, (hx + 40, hy), tgt, 300)
        if k > 0.3: back_figure(d, 690, 1560, 4.2, t, a=min(1, (k - 0.3) / 0.4), tense=t > pp[2])
        post(d, 600, 70, 1860)  # the roof beam in front of its left side
        p = girl(d, 230, 1660, s=1.15, la=-20, ra=100, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])

def post(d, x, y0, y1, w=74):
    """An old wooden roof beam, standing upright."""
    rrect(d, x - w / 2, y0, x + w / 2, y1, r=4, fill=(104, 72, 44), w=8)
    for gx, gy0, gy1 in ((-14, 0.1, 0.5), (10, 0.3, 0.8), (-4, 0.55, 0.95)):
        line(d, [(x + gx, y0 + (y1 - y0) * gy0), (x + gx + 4, y0 + (y1 - y0) * gy1)], 4, (74, 50, 30))

COAT, COAT_D, FEDORA, BAND = (178, 140, 92), (140, 106, 66), (82, 60, 44), (40, 30, 26)
def back_figure(d, x, y, s, t, a=1.0, tense=False):
    """The intruder from behind, in torchlight: a tall, lumpy trench coat (belted, collar up) and a fedora. No face: it faces away."""
    def q(px, py): return (x + px * s, y + py * s)
    def col(c_): return c_ + (int(255 * a),)
    br = math.sin(t * 2.4) * 1.4  # breathing: the lumps under the coat shift a little
    jit = math.sin(t * 40) * 0.8 if tense else 0  # it goes very still... then twitches
    for lx in (-9, 9): line(d, [q(lx, -16), q(lx, 0)], 6 * s, col(INK))  # trouser legs
    coat = [(-17, -94), (-23 - br, -76), (-18, -64), (-26 + br, -46), (-21, -30), (-27, -12), (-22, -10),
            (22, -10), (27, -12), (22, -30), (28 - br, -48), (19, -64), (24 + br, -78), (17, -94)]
    c.poly(d, [q(px + jit, py) for px, py in coat], col(COAT), 5)
    line(d, [q(0 + jit, -92), q(0 + jit, -12)], 2.5 * s, col(COAT_D))  # back seam and vent
    line(d, [q(-24 + jit, -52), q(24 + jit, -52)], 5 * s, col(COAT_D))  # belt
    for sx in (-1, 1): c.poly(d, [q(sx * 17 + jit, -94), q(sx * 13 + jit, -112), q(sx * 3 + jit, -98)], col(COAT), 4)  # collar up
    d.ellipse([P(q(-25 + jit, -114)[0]), P(q(0, -118)[1]), P(q(25 + jit, -114)[0]), P(q(0, -108)[1])], fill=col(FEDORA), outline=col(INK), width=P(4))  # brim
    crown = [(-14, -114), (-13, -128), (-5, -133), (0, -130), (5, -133), (13, -128), (14, -114)]  # pinched fedora crown
    c.poly(d, [q(px + jit, py) for px, py in crown], col(FEDORA), 4)
    line(d, [q(-14 + jit, -117), q(14 + jit, -117)], 3 * s, col(BAND))  # hat band

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .8), (1, .3), (1, .9), (2, .4), (2, .9), (3, .9), (4, .5), (4, .95), (5, .9), (6, .9), (7, .5), (7, .99)])
