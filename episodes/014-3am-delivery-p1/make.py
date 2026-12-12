"""The 3 AM Delivery, Part 1 (comic style). Usage: make.py preview | render [--force]
Parts 2 and 3 import the helpers below (package, key, note, led, hale, hale_close, clipped, glow)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['A PACKAGE', 'EVERY NIGHT AT 3:07'], 'FOLLOW FOR PART 2', 1640
SCENES = [
    [('curious', 'Every night at 3:07 AM, someone knocks on my door.')],
    [('creeped out', "When I open it, nobody's there."), ('creeped out', 'Just a little brown package.')],
    [('confused', 'My name is on it.'), ('confused', 'I never ordered anything.')],
    [('creeped out', 'My doorbell camera never catches who leaves it.')],
    [('dramatic whisper', "Inside, there's always one thing."), ('dramatic whisper', 'An old brass key.')],
    [('nervous', 'Every night, another key.'), ('nervous', 'Same box, same handwriting.')],
    [('gasps', 'Last night, there were seven keys.'), ('dramatic whisper', 'And a note that said, "It\'s time."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (8, 12, 40, 50)
STEP = (250, 1290)        # where the package sits in his_door_night: on the step, left of the door (background coordinates)
CARD, BOX, BOX_D = (238, 226, 200), (176, 126, 78), (140, 96, 56)
BRASS, BRASS_D = (222, 176, 72), (150, 108, 34)
PJ = dict(shirt=(58, 72, 120), top='tee', pants=(96, 110, 150))  # at home at 3 AM: navy sleep tee, blue-grey pyjama trousers

# ---------- helpers (parts 2 and 3 import these) ----------
def clipped(d, box, fn):
    """Draw fn(layer_draw) on its own layer, cut to box, then lay it on the frame."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); r = fn(ImageDraw.Draw(lay))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return r

def glow(d, x, y, r, col=(255, 226, 140), k=1.0):
    if k <= 0.02: return
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, 'RGBA')
    for j in range(8):
        rr = r * (1 - j / 9)
        ld.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=col + (int(34 * k),))
    d._image.alpha_composite(lay)

def package(d, x, y, s=1.0, label='HALE', k=1.0, open_=False):
    """The small brown package standing on y (its bottom), string cross, a white label in marker. open_: flaps up, no lid string."""
    if k <= 0.05: return
    s *= k
    w, h, top = 150 * s, 110 * s, 40 * s
    c.poly(d, [(x - w, y - h), (x + w, y - h), (x + w, y), (x - w, y)], BOX, 8 * s)           # front
    c.poly(d, [(x - w, y - h), (x - w + top, y - h - top), (x + w + top, y - h - top), (x + w, y - h)], (196, 146, 96), 8 * s)  # lid
    c.poly(d, [(x + w, y - h), (x + w + top, y - h - top), (x + w + top, y - top), (x + w, y)], BOX_D, 8 * s)  # side
    if open_:
        c.poly(d, [(x - w, y - h), (x - w - 20 * s, y - h - 90 * s), (x - w + 30 * s, y - h - 100 * s), (x - w + top, y - h - top)], (196, 146, 96), 7 * s)
        c.poly(d, [(x + w, y - h), (x + w + 60 * s, y - h - 110 * s), (x + w + top + 40 * s, y - h - 100 * s), (x + w + top, y - h - top)], (196, 146, 96), 7 * s)
        c.poly(d, [(x - w + 10 * s, y - h), (x - w + top, y - h - top + 6 * s), (x + w + top - 8 * s, y - h - top + 6 * s), (x + w - 6 * s, y - h)], (60, 40, 24), 0, None)
    else:
        line(d, [(x, y), (x, y - h), (x + top, y - h - top)], 5 * s, (240, 232, 210))
        line(d, [(x - w + top / 2, y - h - top / 2), (x + w + top / 2, y - h - top / 2)], 5 * s, (240, 232, 210))
    if label:
        rrect(d, x - w + 18 * s, y - h + 22 * s, x - 14 * s, y - 22 * s, r=6 * s, fill=WHITE, w=5 * s)
        ctext(d, x - w / 2 + 2 * s, y - h / 2, label, 44 * s, INK)

def key(d, x, y, s=1.0, ang=0, k=1.0, shine=False):
    """An old brass key: round bow with a hole, a long shaft, two teeth. (x, y) is the bow's centre; ang in degrees, 0 = shaft to the right."""
    if k <= 0.05: return
    s *= k
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def R(u, v): return (x + u * s * ca - v * s * sa, y + u * s * sa + v * s * ca)
    if shine: glow(d, x + 70 * s * ca, y + 70 * s * sa, 170 * s)
    line(d, [R(30, 0), R(190, 0)], 20 * s, BRASS_D); line(d, [R(30, 0), R(188, 0)], 10 * s, BRASS)
    for u in (150, 180):
        c.poly(d, [R(u - 10, 0), R(u + 10, 0), R(u + 10, 34), R(u - 10, 34)], BRASS, 5 * s)
    circ(d, x, y, 40 * s, fill=BRASS, outline=BRASS_D, w=8 * s)
    circ(d, x, y, 16 * s, fill=(60, 44, 30), outline=BRASS_D, w=5 * s)
    circ(d, *R(-14, -22), 6 * s, fill=(255, 244, 200), outline=None, w=0)

def note(d, x, y, txt="IT'S TIME", k=1.0, tilt=0):
    """A small cream note with shaky marker writing."""
    if k <= 0.05: return
    w, h = c.ctw(txt, 54 * k) + 80 * k, 170 * k
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=8 * k, fill=(250, 244, 220), w=6 * k)
    for j, ch in enumerate(txt):  # shaky: each letter bobs a little
        cx = x - c.ctw(txt, 54 * k) / 2 + c.ctw(txt[:j], 54 * k) + c.ctw(ch, 54 * k) / 2
        ctext(d, cx, y + math.sin(j * 2.1) * 6 * k + tilt, ch, 54 * k, (40, 40, 60))

def led(d, x, y, txt, k=1):
    if k <= 0.05: return
    w = c.ctw(txt, 54 * k) / 2 + 30 * k
    rrect(d, x - w, y - 46 * k, x + w, y + 46 * k, r=12 * k, fill=(20, 20, 26), w=6 * k)
    ctext(d, x, y, txt, 54 * k, (255, 70, 60))

def hale(d, x, y, s, t, f, **kw):
    """Hale at home at night: his hair and face as cast, in his navy sleep tee and pyjama trousers."""
    return c.cast(d, 'hale', x, y, s=s, t=t, face=f, **{**PJ, **kw})

def hale_close(d, box, x, head_y, s, t, f, **kw):
    """Hale close up, head and shoulders, cut to his panel."""
    return clipped(d, box, lambda ld: hale(ld, x, head_y + 335 * s, s, t, f, **kw))

def feed(d, box, t, start=(3, 6, 52)):
    """Doorbell-camera look over a panel: dark corners, REC readout, a thin white frame."""
    x0, y0, x1, y1 = box
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, 'RGBA')
    for j in range(10):
        m = 30 + j * 14
        ld.rectangle([P(x0), P(y0), P(x1), P(y1)], outline=(0, 0, 0, 26), width=P(m))
    d._image.alpha_composite(lay)
    for (ax, ay), (bx, by), (cx_, cy_) in [((x0 + 50, y0 + 130), (x0 + 50, y0 + 60), (x0 + 120, y0 + 60)),
                                           ((x1 - 120, y0 + 60), (x1 - 50, y0 + 60), (x1 - 50, y0 + 130)),
                                           ((x0 + 50, y1 - 130), (x0 + 50, y1 - 60), (x0 + 120, y1 - 60)),
                                           ((x1 - 120, y1 - 60), (x1 - 50, y1 - 60), (x1 - 50, y1 - 130))]:
        line(d, [(ax, ay), (bx, by), (cx_, cy_)], 6, WHITE)
    c.rec(d, x0 + 90, y1 - 190, t, start)

# ---------- this part ----------
DOOR_TOP = (TOP, 'his_door_night', (540, 1020), None, 1.05)
ROOM_BOT = (BOT, 'bedroom', (400, 1100), NIGHT, 1.05)

def panels(i, t, T):
    if i == 0: return [(TOP, 'bedroom', (400, 1000), NIGHT, 1.05), (BOT, 'his_door_night', (540, 1180), None, 1.05)]
    if i == 1: return [(ONE, 'his_door_night', (540, 1100), None, 1.05)]
    if i == 2: return [(TOP, 'speed', (70, 52, 40), (92, 70, 54)), ROOM_BOT]
    if i == 3: return [(ONE, 'his_door_night', (380, 1150), (0, 30, 20, 70), 1.25)]
    if i == 4: return [(TOP, 'speed', (40, 34, 60), (58, 50, 84)), ROOM_BOT]
    if i == 5: return [(ONE, 'bedroom', (430, 1100), NIGHT, 1.05)]
    return [(TOP, 'speed', (40, 34, 60), (58, 50, 84)), (BOT, 'speed', (70, 30, 36), (96, 42, 48))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][6][0], g[0]['words'][7][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[0]['words'][6][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][1][0], g[0]['words'][2][0], g[0]['words'][3][0], g[1]['words'][1][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][4][0], g[0]['words'][5][0], g[1]['words'][5][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[0], 'step'), (pp[0] + 0.28, 'step')], 1: lambda: [(T['segs'][0]['words'][0][0], 'creak')],
            6: lambda: [(pp[2], 'whoosh')]}.get(i, list)()

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: 3:07 AM, his door, a package labelled HALE with a brass key glowing on it; below, Hale jolts up inside
        sx, sy = c.MAP[1](*STEP)
        package(d, sx + 60, sy, 1.2)
        key(d, sx + 10, sy - 200, 1.0, ang=-12, shine=True)
        led(d, 800, 1130, '3:07 AM')
        knock = t < 0.7 or t > pp[0]
        if knock: starburst(d, 820, 1420, min(1, pop(t, -0.3 if t < 0.7 else pp[0])) * 0.85, 'KNOCK!')
        hale_close(d, TOP, 300, 570, 1.4, t + 0.5, 'o' if t < 0.9 else f, look=1, lean=-12 * max(0, 1 - t / 0.6), la=-30, ra=-120)
        if t > pp[1] + 0.3: sign(d, 780, 580, 'WHO?!', min(1, pop(t, pp[1] + 0.3)), 56, YEL, INK)
    elif i == 1:
        # he opens up: nobody on the step, looks left and right; then the little brown package
        sx, sy = c.MAP[0](*STEP)
        look = -1 if (t % 1.6) < 0.8 else 1
        hale(d, 700, 1640, 1.3, t, f, look=look, la=-20, ra=20)
        if t > pp[0]: starburst(d, 300, 620, min(1, pop(t, pp[0])) * 0.8, 'NOBODY')
        if t > pp[1]: package(d, sx, sy, 0.9, k=min(1, pop(t, pp[1])))
    elif i == 2:
        # close on the package: the label says HALE; below, Hale frowning: he never ordered anything
        package(d, 500, 780, 2.2, label='')
        if t > pp[0]:
            k = min(1, pop(t, pp[0]))
            rrect(d, 500 - 300, 780 - 220, 500 - 40, 780 - 70, r=10, fill=WHITE, w=6)
            ctext(d, 500 - 170, 780 - 145, 'HALE', 86 * k, INK)
        hale_close(d, BOT, 540, 1380, 2.0, t, f, look=0, la=-10, ra=10)
        if t > pp[1]: sign(d, 760, 1150, '0 ORDERS', min(1, pop(t, pp[1])), 52, RED, WHITE)
    elif i == 3:
        # the doorbell camera: the step is empty... then the package is just there, nobody in frame
        sx, sy = c.MAP[0](*STEP)
        if t > pp[1]: package(d, sx, sy, 1.1, k=min(1, pop(t, pp[1], 0.12)))
        feed(d, ONE, t)
        if t > pp[0]: sign(d, 540, 560, 'NOBODY ON CAMERA', min(1, pop(t, pp[0])), 56, RED, WHITE)
        if t > pp[1] + 0.4: starburst(d, 780, 900, min(1, pop(t, pp[1] + 0.4)) * 0.75, '???')
    elif i == 4:
        # the open box: an old brass key rises out of it; below, Hale whispering
        package(d, 520, 900, 2.0, label='HALE', open_=True)
        if t > pp[1]:
            u = min(1, (t - pp[1]) / 0.6)
            key(d, 440, 760 - 260 * u, 1.5, ang=-8, k=min(1, pop(t, pp[1])), shine=True)
        if t > pp[0]: sign(d, 780, 450, 'ONE THING', min(1, pop(t, pp[0])), 50, YEL, INK)
        hale_close(d, BOT, 540, 1380, 2.0, t, f, look=0, la=-10, ra=10)
    elif i == 5:
        # every night another key: they pop in a row on his wall board; two labels, same handwriting
        hale(d, 830, 1800, 1.15, t, f, look=-1, la=-20, ra=-100)
        n = sum(1 for p in pp[:4] if t >= p)
        rrect(d, 80, 420, 640, 880, r=14, fill=(120, 92, 64), w=8)  # a cork board
        rrect(d, 104, 444, 616, 856, r=8, fill=(196, 160, 112), w=4)
        for j in range(6):
            if j < n or (j >= 4 and t > pp[3] + 0.3 * (j - 3)):
                t0 = pp[j] if j < 4 else pp[3] + 0.3 * (j - 3)
                kx, ky = 190 + (j % 3) * 170, 540 + (j // 3) * 200
                circ(d, kx, ky - 50, 9, fill=RED, w=4)
                key(d, kx, ky, 0.55, ang=90, k=min(1, pop(t, t0)))
        if t > pp[4]:
            for j, x in enumerate((230, 560)):
                k = min(1, pop(t, pp[4] + 0.15 * j))
                if k > 0.05:
                    rrect(d, x - 140 * k, 1080 - 60 * k, x + 140 * k, 1080 + 60 * k, r=6 * k, fill=WHITE, w=6 * k)
                    ctext(d, x, 1080, 'HALE', 66 * k, INK)
        if t > pp[5]: sign(d, 400, 1260, 'SAME HAND', min(1, pop(t, pp[5])), 50, RED, WHITE)
    else:
        # last night: seven keys fanned out of the box; then a note: IT'S TIME
        package(d, 540, 900, 1.8, label='HALE', open_=True)
        if t > pp[0]:
            for j in range(7):
                k = min(1, pop(t, pp[0] + 0.07 * j))
                key(d, 540 + (j - 3) * 40, 690, 1.0, ang=-90 + (j - 3) * 16, k=k, shine=(j == 3))
        if t > pp[1]: starburst(d, 820, 470, min(1, pop(t, pp[1])) * 0.75, '7 KEYS')
        hale_close(d, BOT, 280, 1380, 1.6, t, f, look=1, la=-10, ra=10)
        if t > pp[2]: note(d, 730, 1250, k=min(1, pop(t, pp[2], 0.4)))

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .8), (1, .9), (2, .9), (3, .9), (4, .9), (5, .95), (6, .6), (6, .99)])
