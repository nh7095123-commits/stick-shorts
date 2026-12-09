"""The Camera on My Window, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, girl, guy, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the comment prompt card
PART, HOOK, END_CARD, END_Y = 3, ['THREE PAIRS', 'OF EYES'], 'NAME THE RACCOONS!', 1580
SCENES = [
    [('dramatic whisper', 'So there it was, behind the beam, with its back to me.')],
    [('nervous', 'Slowly, it turned around,'), ('nervous', 'taller than me.'), ('nervous', 'The hat fell off.')],
    [('gasps, then laughing', 'It was a raccoon'), ('gasps, then laughing', 'standing on another raccoon,'),
     ('gasps, then laughing', 'standing on another raccoon'), ('gasps, then laughing', 'in a trench coat.')],
    [('amused', "Behind them was a pile of everything I'd lost this month,"), ('amused', 'my earbuds, my car keys,'),
     ('amused', "and Mr. Hale's garden gnome.")],
    [('warm', 'He came over, saw them,'), ('warm', 'and laughed for the first time.')],
    [('warm', 'We called animal rescue together.'), ('warm', 'They let the raccoons keep the coat,')],
    [('playful', 'and every night at 2,'), ('playful', 'Mr. Hale still texts me.'), ('playful', 'Any sign of the gentleman?')],
]
ONE = (26, 60, 1054, 1860)
DARK, DIM, LAMP = (0, 0, 20, 150), (0, 0, 20, 110), (0, 0, 20, 70)
GREY, FUR, COAT, LINING, HATC = (150, 150, 162), (118, 118, 130), (196, 156, 98), (70, 48, 40), (58, 44, 38)


def panels(i, t, T):
    if i < 4: return [(ONE, 'attic_night', (432, 900), DARK if i < 2 else DIM)]
    if i == 4: return [(ONE, 'attic_night', (432, 900), LAMP)]
    if i == 5: return [(ONE, 'street', (540, 1000))]
    return [(ONE, 'bedroom', (500, 1000))]

def pops(i, T):
    g = T['segs']; w = lambda s, k: g[s]['words'][k][0]
    return [lambda: [w(0, 4), w(0, 7), w(0, 9)], lambda: [w(0, 2), g[1]['t0'], w(2, 1)],
            lambda: [w(0, 3), w(1, 3), w(2, 3), w(3, 2)], lambda: [w(1, 1), w(1, 4), w(2, 4)],
            lambda: [g[0]['t0'] + 0.1, w(1, 1)], lambda: [w(0, 3), w(1, 6)],
            lambda: [w(0, 4), g[2]['t0'], g[-1]['t1'] + 0.35]][i]()


# ---------- torch (same as part 2) ----------
def beam(d, o, tgt, r=170):
    """Torch light: a soft warm cone from o that widens to a round spot of radius r at tgt. Drawn before characters."""
    dx, dy = tgt[0] - o[0], tgt[1] - o[1]; n = math.hypot(dx, dy); px, py = -dy / n * r, dx / n * r
    m = Image.new('L', d._image.size, 0); md = ImageDraw.Draw(m)
    for k_, a in ((1.0, 60), (0.7, 100)):
        md.polygon([(P(o[0]), P(o[1])), (P(tgt[0] + px * k_), P(tgt[1] + py * k_)), (P(tgt[0] - px * k_), P(tgt[1] - py * k_))], fill=a)
        md.ellipse([P(tgt[0] - r * k_), P(tgt[1] - r * k_), P(tgt[0] + r * k_), P(tgt[1] + r * k_)], fill=a)
    lay = Image.new('RGBA', m.size, (255, 236, 160, 0)); lay.putalpha(m); d._image.alpha_composite(lay)

def torch(d, h):
    rrect(d, h[0] - 4, h[1] - 18, h[0] + 52, h[1] + 18, r=6, fill=(60, 60, 70), w=5)
    circ(d, h[0], h[1], 13.8, fill=WHITE, w=8)

def hand(x, y, s, a):
    """Where girl(x, y, s, ra=a) puts her right hand, so the beam can be drawn before her."""
    nx, ny = x, y - 268 * s
    return (nx + 34 * s + 118 * s * math.sin(math.radians(a)), ny + 22 * s + 118 * s * math.cos(math.radians(a)))


# ---------- the raccoons ----------
def ell(d, cx, cy, rx, ry, fill, w=6, outline=INK):
    d.ellipse([P(cx - rx), P(cy - ry), P(cx + rx), P(cy + ry)], fill=fill, outline=outline if w else None, width=P(w) if w else 0)

def rac(d, cx, cy, s, k=1.0, look=0, t=0):
    """A raccoon head: grey, round ears, black mask, white brows and muzzle."""
    if k <= 0.05: return
    s = s * k
    for sx in (-1, 1):
        ell(d, cx + sx * 44 * s, cy - 40 * s, 20 * s, 20 * s, GREY, 6 * s)
        ell(d, cx + sx * 44 * s, cy - 40 * s, 9 * s, 9 * s, (220, 160, 170), 0)
    ell(d, cx, cy, 66 * s, 56 * s, GREY, 7 * s)
    for sx in (-1, 1): ell(d, cx + sx * 26 * s, cy - 24 * s, 18 * s, 7 * s, (245, 245, 248), 0)  # white brows
    c.poly(d, [(cx - 58 * s, cy - 8 * s), (cx - 10 * s, cy - 14 * s), (cx + 10 * s, cy - 14 * s), (cx + 58 * s, cy - 8 * s),
               (cx + 46 * s, cy + 14 * s), (cx + 10 * s, cy + 6 * s), (cx - 10 * s, cy + 6 * s), (cx - 46 * s, cy + 14 * s)], (30, 30, 36), outline=None)
    blink = (t + cx * 0.01) % 3.3 < 0.12
    for sx in (-1, 1):
        ex = cx + sx * 26 * s
        if blink: line(d, [(ex - 7 * s, cy), (ex + 7 * s, cy)], 4 * s, WHITE); continue
        ell(d, ex, cy, 8 * s, 8 * s, WHITE, 0); ell(d, ex + look * 3 * s, cy + 1 * s, 4 * s, 4 * s, INK, 0)
    ell(d, cx, cy + 28 * s, 26 * s, 18 * s, (245, 245, 248), 0)
    ell(d, cx, cy + 18 * s, 9 * s, 6 * s, INK, 0)
    d.arc([P(cx - 10 * s), P(cy + 18 * s), P(cx + 10 * s), P(cy + 36 * s)], 20, 160, fill=INK, width=P(3 * s))

def hat(d, cx, cy, s, ang=0):
    """A dark fedora centred on its brim at (cx, cy), rotated by ang degrees."""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    R = lambda px, py: (cx + (px * ca - py * sa) * s, cy + (px * sa + py * ca) * s)
    brim = [R(95 * math.cos(math.radians(j * 15)), 18 * math.sin(math.radians(j * 15))) for j in range(24)]
    c.poly(d, brim, HATC, 6)
    c.poly(d, [R(-55, -2), R(-50, -70), R(0, -60), R(50, -70), R(55, -2)], HATC, 6)
    c.poly(d, [R(-54, -4), R(-53, -22), R(53, -22), R(54, -4)], (30, 24, 22), outline=None)  # band

def tail(d, x, y, s, t):
    sw = math.sin(t * 4) * 10
    for j in range(6):
        u0, u1 = j / 6, (j + 1) / 6
        p = lambda u: (x + (70 + 40 * u) * u * s, y - (10 + 60 * u * u) * s + sw * u)
        line(d, [p(u0), p(u1)], 30 * s, INK); line(d, [p(u0), p(u1)], 22 * s, (40, 40, 46) if j % 2 else GREY)

def stack(d, x, y, s, t, sy=1.0, hat_on=True, hat_k=0.0, disguise=False, mid=0.0, bot=0.0, look=0, wob=0.0, sleeve=(0, 0)):
    """Three raccoons in a trench coat, feet at (x, y). sy < 1: crouched. hat_k: 0 on the head, 1 fallen to the floor.
    disguise: the face is a shadow under the hat with two glowing eyes. mid, bot: coat open, middle and bottom raccoons popping out."""
    q = lambda px, py: (x + px * s + wob * py / -600 * 14 * s, y + py * s * sy)
    op = min(1, max(mid, bot))
    revealed = not disguise
    for fx in (-30, 30):  # feet: shoes in the dark, grey paws once seen
        ell(d, *q(fx, -8), 26 * s, 13 * s, (40, 36, 40) if disguise else GREY, 5 * s)
    if revealed and op > 0.05: tail(d, *q(70, -40), s, t)
    shell = [q(-80, -470), q(80, -470), q(112, -40), q(-112, -40)]
    c.poly(d, shell, LINING if op > 0 else COAT, 8 * s)
    if bot > 0.05: rac(d, *q(0, -175), s * 0.95, min(1.15, bot), look, t + 1)
    if mid > 0.05: rac(d, *q(0, -345), s * 0.95, min(1.15, mid), -look, t + 2)
    gi, gb = 8 + 66 * op, 8 + 82 * op  # inner edges of the flaps at the shoulders and the hem
    for sx in (-1, 1):
        c.poly(d, [q(sx * 80, -470), q(sx * gi, -470), q(sx * gb, -40), q(sx * 112, -40)], COAT, 8 * s)
        line(d, [q(sx * (gi + 12), -320), q(sx * (gb + 6), -300)], 5 * s, (150, 112, 66))  # belt
        for by in (-420, -330, -240):
            if op < 0.3: circ(d, *q(sx * 26, by), 7 * s, fill=(110, 80, 50), w=3 * s)
        c.poly(d, [q(sx * 80, -470), q(sx * 30, -470), q(sx * 26, -530), q(sx * 74, -505)], COAT, 6 * s)  # collar up
    for sx, ang in ((-1, sleeve[0]), (1, sleeve[1])):
        p0 = q(sx * 84, -455); a = math.radians(ang)
        p1 = (p0[0] + sx * 200 * s * math.sin(a) + sx * 24 * s, p0[1] + 200 * s * math.cos(a) * sy)
        line(d, [p0, p1], 40 * s, INK); line(d, [p0, p1], 28 * s, COAT)
        ell(d, *p1, 17 * s, 15 * s, (40, 36, 40) if disguise else GREY, 5 * s)
    hx, hy = q(0, -540)
    if disguise:
        ell(d, hx, hy, 64 * s, 54 * s, (26, 24, 30), 6 * s)
        if int(t * 1.3) % 4 != 3:
            for sx in (-1, 1): ell(d, hx + sx * 24 * s, hy + 4 * s, 10 * s, 7 * s, (250, 240, 150), 0)
    else:
        rac(d, hx, hy, s, 1, look, t)
    if hat_on:
        if hat_k <= 0: hat(d, hx, hy - (22 if disguise else 44) * s, s)
        else:
            k = min(1, hat_k)
            hat(d, hx + 190 * s * k, hy - 30 * s + (y - 20 - hy + 30 * s) * k * k, s, 160 * k)
    return (hx, hy)


# ---------- props ----------
def earbuds(d, x, y, k):
    if k <= 0.05: return
    for sx in (-1, 1):
        ell(d, x + sx * 30 * k, y, 20 * k, 20 * k, WHITE, 5)
        line(d, [(x + sx * 30 * k, y + 14 * k), (x + sx * 36 * k, y + 60 * k)], 12 * k, INK)
        line(d, [(x + sx * 30 * k, y + 14 * k), (x + sx * 36 * k, y + 60 * k)], 6 * k, WHITE)

def keys(d, x, y, k):
    if k <= 0.05: return
    circ(d, x, y, 26 * k, fill=None, w=8 * k)
    for ang, col in ((40, (220, 180, 60)), (110, (190, 192, 200))):
        a = math.radians(ang); bx, by = x + 26 * k * math.cos(a), y + 26 * k * math.sin(a)
        ex, ey = bx + 70 * k * math.cos(a), by + 70 * k * math.sin(a)
        line(d, [(bx, by), (ex, ey)], 18 * k, INK); line(d, [(bx, by), (ex, ey)], 10 * k, col)
        ell(d, bx, by, 18 * k, 18 * k, col, 6 * k)
    rrect(d, x - 60 * k, y - 20 * k, x - 24 * k, y + 20 * k, r=8 * k, fill=(60, 60, 70), w=5 * k)  # car fob

def gnome(d, x, y, k):
    """Garden gnome, feet at (x, y)."""
    if k <= 0.05: return
    s = k
    c.poly(d, [(x - 44 * s, y), (x + 44 * s, y), (x + 34 * s, y - 70 * s), (x - 34 * s, y - 70 * s)], (60, 110, 200), 6 * s)
    c.poly(d, [(x - 34 * s, y - 70 * s), (x + 34 * s, y - 70 * s), (x, y - 20 * s)], WHITE, 6 * s)  # beard
    ell(d, x, y - 92 * s, 26 * s, 22 * s, (250, 214, 186), 6 * s)
    ell(d, x, y - 84 * s, 8 * s, 6 * s, (230, 130, 120), 0)
    c.poly(d, [(x - 34 * s, y - 104 * s), (x + 34 * s, y - 104 * s), (x + 10 * s, y - 190 * s)], RED, 6 * s)
    for sx in (-1, 1): ell(d, x + sx * 10 * s, y - 96 * s, 3.5 * s, 3.5 * s, INK, 0)

def pile(d, x, y, t, pp):
    """The raccoons' stash: a heap of odd things, then the three named finds on top."""
    c.poly(d, [(x - 230, y), (x - 170, y - 80), (x - 60, y - 120), (x + 70, y - 110), (x + 190, y - 70), (x + 240, y)], (120, 96, 80), 8)
    rrect(d, x - 150, y - 110, x - 60, y - 70, r=18, fill=(240, 140, 180), w=6)  # one pink slipper
    line(d, [(x + 90, y - 110), (x + 170, y - 70)], 14, (200, 202, 210))  # a spoon
    ell(d, x + 90, y - 110, 18, 12, (200, 202, 210), 5)
    line(d, [(x - 20, y - 120), (x + 30, y - 150), (x + 50, y - 128)], 22, (90, 160, 110))  # a sock
    earbuds(d, x - 110, y - 190, min(1, pop(t, pp[0])))
    keys(d, x + 110, y - 180, min(1, pop(t, pp[1])))
    gnome(d, x + 10, y - 110, min(1.15, pop(t, pp[2], 0.35)) * 1.15)

def van(d, x, y, k=1.0):
    """Animal rescue van, wheels on y, front facing left at x."""
    rrect(d, x, y - 260, x + 560, y - 40, r=34, fill=WHITE, w=9)
    c.poly(d, [(x, y - 200), (x + 120, y - 200), (x + 120, y - 120), (x, y - 120)], (150, 200, 240), 7)  # windscreen
    rrect(d, x + 4, y - 112, x + 556, y - 82, r=4, fill=(60, 160, 110), outline=None, w=0)
    text(d, x + 350, y - 180, 'ANIMAL', 46, (60, 160, 110)); text(d, x + 350, y - 130, 'RESCUE', 46, (60, 160, 110))
    for wx in (x + 110, x + 440):
        circ(d, wx, y - 34, 46, fill=(40, 40, 46), w=8); circ(d, wx, y - 34, 18, fill=(190, 190, 200), w=5)

def phone(d, cx, cy, k, bubble, t):
    if k <= 0.05: return
    w, h = 400 * k, 680 * k
    rrect(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r=50 * k, fill=(30, 30, 36), w=8)
    rrect(d, cx - w / 2 + 18 * k, cy - h / 2 + 40 * k, cx + w / 2 - 18 * k, cy + h / 2 - 40 * k, r=24 * k, fill=(246, 244, 250), outline=None, w=0)
    hy = cy - h / 2 + 100 * k
    circ(d, cx - w / 2 + 80 * k, hy, 32 * k, fill=(140, 144, 152), w=5 * k)
    ctext(d, cx - w / 2 + 128 * k, hy, 'Mr. Hale', 40 * k, INK, anchor='lm')
    line(d, [(cx - w / 2 + 30 * k, hy + 50 * k), (cx + w / 2 - 30 * k, hy + 50 * k)], 3 * k, (200, 200, 210))
    if bubble > 0.05:
        b = bubble; bx0, by0 = cx - w / 2 + 36 * k, cy - 120 * k
        rrect(d, bx0, by0, bx0 + 320 * b * k, by0 + 220 * b * k, r=30 * b * k, fill=(226, 228, 236), w=5)
        for j, l in enumerate(('Any sign of', 'the gentleman?')):
            ctext(d, bx0 + 24 * b * k, by0 + (48 + j * 52) * b * k, l, 40 * b * k, INK, anchor='lm')
        hat(d, bx0 + 260 * b * k, by0 + 182 * b * k, 0.3 * b * k)
        ctext(d, bx0 + 24 * b * k, by0 + 172 * b * k, '2:00 AM', 26 * b * k, (120, 120, 130), anchor='lm')


def post(d, x, y0, y1, w=74):
    """An old wooden roof beam, standing upright."""
    rrect(d, x - w / 2, y0, x + w / 2, y1, r=4, fill=(104, 72, 44), w=8)
    for gx, gy0, gy1 in ((-14, 0.1, 0.5), (10, 0.3, 0.8), (-4, 0.55, 0.95)):
        line(d, [(x + gx, y0 + (y1 - y0) * gy0), (x + gx + 4, y0 + (y1 - y0) * gy1)], 4, (74, 50, 30))

COAT, COAT_D, FEDORA, BAND = (178, 140, 92), (140, 106, 66), (82, 60, 44), (40, 30, 26)
def back_figure(d, x, y, s, t, a=1.0, tense=False, xs=1.0):
    """The intruder from behind, in torchlight: a tall, lumpy trench coat (belted, collar up) and a fedora. No face: it faces away."""
    def q(px, py): return (x + px * s * xs, y + py * s)  # xs < 1: turning, seen edge-on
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


def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:  # picks up where part 2 cut: the torch on the figure behind the beam, its back to her
        H_ = hand(230, 1660, 1.15, 100)
        beam(d, (H_[0] + 40, H_[1]), (680 + math.sin(t * 2) * 12, 1250), 300)
        back_figure(d, 690, 1560, 4.2, t, tense=t > pp[2])
        post(d, 600, 70, 1860)
        shiver = math.sin(t * 40) * 3
        p = girl(d, 230 + shiver, 1660, s=1.15, la=-20, ra=100, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])
    elif i == 1:  # slowly it turns around (glowing eyes under the hat), taller than her; the hat falls
        turn = min(1, max(0, (t - pp[0]) / 1.0))
        H_ = hand(230, 1660, 1.0, 120)
        beam(d, (H_[0] + 40, H_[1]), (720 + 80 * turn, 1240), 260)
        hat_k = min(1, max(0, (t - pp[2]) / 0.7))
        if turn < 0.5:  # the back of the coat narrows as it turns
            back_figure(d, 690 + 220 * turn, 1560 + 200 * turn, 4.2, t, xs=max(0.08, math.cos(turn * math.pi)))  # steps out from behind the beam as it turns
        else:  # and it's facing her: the eyes under the hat
            k = min(1, (turn - 0.5) / 0.5)
            stack(d, 800, 1660, 1.0, t, sy=1.0, hat_k=hat_k, disguise=hat_k <= 0.15, sleeve=(10, 10), wob=(1 - k) * 6)
        post(d, 600, 70, 1860)
        p = girl(d, 230, 1660, s=1.0, la=-30, ra=120, lean=-10 if t > pp[1] else 0, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])
        if t > pp[1] and t < pp[2] + 0.3:  # measuring: the figure tops her by a head
            for yy in (1660 - 620, 1660 - 420):
                line(d, [(420, yy), (560, yy)], 6, RED)
            line(d, [(490, 1660 - 620), (490, 1660 - 420)], 6, RED)
            starburst(d, 880, 640, min(1, pop(t, pp[1])) * 0.85, 'EEK!')
        if hat_k > 0: starburst(d, 880, 640, min(1, pop(t, pp[2])) * 0.7, 'FLOP')
    elif i == 2:  # the reveal: raccoon, on raccoon, on raccoon, in a trench coat
        mid, bot = min(1.15, pop(t, pp[1], 0.35)), min(1.15, pop(t, pp[2], 0.35))
        H_ = hand(190, 1690, 0.9, 115)
        beam(d, (H_[0] + 40, H_[1]), (660, 1150), 260)
        hat(d, 900, 1640, 0.9, 160)  # the hat where it fell
        stack(d, 660, 1660, 1.0, t, hat_on=False, mid=mid, bot=bot, look=-1, wob=math.sin(t * 5),
              sleeve=(15 + math.sin(t * 8) * 10, 140 if t > pp[0] else 10))  # the top one waves
        bounce = abs(math.sin(t * 10)) * 8
        p = girl(d, 190, 1690 - bounce, s=0.9, la=-150, ra=115, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])
        starburst(d, 880, 760, min(1, pop(t, pp[0])) * 0.8, 'HA!')
        sign(d, 540, 470, '3 RACCOONS. 1 COAT.', min(1, pop(t, pp[3])), 58, YEL, INK)
    elif i == 3:  # their stash
        H_ = hand(150, 1700, 0.85, 105)
        beam(d, (H_[0] + 40, H_[1]), (500, 1380), 240)
        pile(d, 500, 1600, t, pp)
        stack(d, 880, 1680, 0.78, t, hat_on=False, mid=1, bot=1, look=-1, sleeve=(10, 10))
        p = girl(d, 150, 1700, s=0.85, la=-20, ra=105, look=1, face=f, t=t, pj=True)
        torch(d, p['rh'])
        if t > pp[2]: starburst(d, 790, 640, min(1, pop(t, pp[2])) * 0.95, 'WHAT?!', (255, 150, 90))
    elif i == 4:  # Mr. Hale comes up and laughs for the first time
        walk = min(1, max(0, (t - pp[0]) / 1.0)); sw = math.sin(t * 14) * 20 if walk < 1 else 0
        laugh = t > pp[1]; shake = math.sin(t * 22) * 6 if laugh else 0
        stack(d, 860, 1680, 0.78, t, hat_on=False, mid=1, bot=1, look=-1, sleeve=(10, 150 if laugh else 10))
        guy(d, -80 + 340 * walk, 1690 + shake, s=1.0, la=(-40 if laugh else -10 - sw), ra=(40 if laugh else 10 + sw),
            ll=-6 + sw, rl=6 - sw, look=1, face='big' if laugh else 'flat', t=t)
        girl(d, 560, 1690, s=0.92, la=-25, ra=25, look=-1 if not laugh else 1, face=f, t=t, pj=True)
        if laugh: starburst(d, 300, 620, min(1, pop(t, pp[1])) * 1.0, 'HAHA!')
    elif i == 5:  # rescue van; they keep the coat
        vk = 1 - (1 - min(1, max(0, (t - pp[0] + 0.6) / 0.8))) ** 2
        van(d, 1100 - 560 * vk, 1690)
        walk = min(1, t / max(0.1, T['dur']))
        hat_tip = 0 if t < pp[1] else min(1, pop(t, pp[1]))
        hx, hy = stack(d, 560 + 120 * walk, 1680, 0.62, t, hat_on=False, mid=0, bot=0, wob=math.sin(t * 9) * 1.5,
                       sleeve=(10, 150 * hat_tip))
        hat(d, hx, hy - 44 * 0.62 - 8 * hat_tip, 0.62, -10 * hat_tip)  # hat back on, tipped goodbye
        wave = math.sin(t * 8) * 25
        guy(d, 380, 1690, s=0.9, la=-20, ra=150 + wave, look=1, face='smile', t=t)
        girl(d, 170, 1690, s=0.88, la=-150 - wave, ra=20, look=1, face=f, t=t, pj=True)
        if t > pp[1]: starburst(d, 820, 640, min(1, pop(t, pp[1])) * 0.7, 'BYE!')
    else:  # 2am, the text
        sign(d, 540, 470, '2:00 AM', min(1, pop(t, pp[0])), 60, INK, (255, 80, 80))
        phone(d, 720, 1010, min(1, pop(t, 0.15, 0.35)), min(1, pop(t, pp[1], 0.3)), t)
        p = girl(d, 230, 1700, s=1.05, la=-20, ra=150, look=1, face=f, t=t, pj=True)
        rrect(d, p['rh'][0] - 22, p['rh'][1] - 40, p['rh'][0] + 22, p['rh'][1] + 30, r=8, fill=(30, 30, 36), w=5)  # her phone

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .7), (1, .5), (1, .95), (2, .3), (2, .7), (2, .97), (3, .5), (3, .97), (4, .9), (5, .5), (5, .95), (6, .6), (6, .99)])
