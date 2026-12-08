"""The Camera on My Window, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, girl, guy, circ, rrect, line, ctext, starburst, cam_closeup, wall_cam, rec, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ["MY NEIGHBOR'S CAMERA", 'FOLLOWS ME'], 'FOLLOW FOR PART 2', 1000
# (voice tag, caption): the same tags the voice was given, so the face matches the voice
SCENES = [
    [('playfully annoyed', 'My new neighbor installed a security camera.')],
    [('dramatic, amused', 'It points straight at my bedroom window.')],
    [('cheerful sarcasm', 'I waved at it.')],
    [('gasps, playful', 'It turned.'), ('dramatic whisper', 'It followed me across the room.')],
    [('annoyed', 'So I left a note on his door:'), ('annoyed', '"Please move your camera."')],
    [('dramatic', 'The next morning, the note was back on my door.'), ('dramatic', 'Under my writing, one line:')],
    [('dramatic', '"I\'m not watching you."')],
    [('creeped out', 'That night there were two cameras.')],
    [('creeped out', 'And at 2 A.M., his light came on,'), ('creeped out', 'and he just stood at his window.'), ('creeped out', 'Staring at my house.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NOTE_INK, MARKER = (40, 70, 170), (200, 30, 40)


def panels(i, t, T):
    if i == 0: return [(ONE, 'street', (540, 900))]
    if i <= 3: return [(TOP, 'bedroom', (700, 760)), (BOT, 'speed', (40, 20, 30) if i == 3 else (30, 30, 50), (70, 40, 50) if i == 3 else (45, 45, 70))]
    if i == 4: return [(ONE, 'his_door_night', (540, 800))]  # his door: dark slab and brick, unlike her teal one
    if i == 5: return [(ONE, 'porch_dawn', (540, 800))]
    if i == 6: return [(ONE, 'speed', (236, 226, 200), (226, 214, 186))]
    if i == 7: return [(ONE, 'neighbor_night', (700, 820))]
    return [(TOP, 'neighbor_night', (770, 490)), (BOT, 'bedroom', (500, 1000))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][6][0]], lambda: [g[0]['last']], lambda: [g[0]['t0']], lambda: [g[0]['t0']],
            lambda: [g[0]['words'][4][0], g[1]['t0']], lambda: [g[1]['t0']], lambda: [w[0] for w in g[0]['words']],
            lambda: [g[0]['words'][4][0], g[0]['words'][5][0]],
            lambda: [g[0]['words'][2][0], g[0]['words'][5][0], g[-1]['t1'] + 0.35]][i]()

def note(d, x, y, k, lines2=0.0, scribble=False):
    """The paper note: her line in blue pen, his reply in red marker below."""
    if k <= 0.05: return
    w, h = 170 * k, 130 * k
    d.polygon([(P(x - w), P(y - h)), (P(x + w), P(y - h + 8)), (P(x + w - 4), P(y + h)), (P(x - w + 6), P(y + h - 6))], fill=(252, 250, 236), outline=INK, width=P(5))
    ctext(d, x, y - 62 * k, 'PLEASE MOVE', 34 * k, NOTE_INK); ctext(d, x, y - 22 * k, 'YOUR CAMERA.', 34 * k, NOTE_INK)
    if scribble and lines2 > 0:
        for j in range(3):  # unreadable from here: the close-up reveals it
            line(d, [(x - 120 * k + 80 * j * k, y + 50 * k), (x - 80 * k + 80 * j * k, y + 40 * k)], 8, MARKER)

GLASS = [(575, 357), (957, 315), (957, 649), (575, 674)]  # his upstairs window's glass in neighbor_night.png (it is drawn in slight perspective)

def his_window(d, M, lit, t, man=0.0, eyes=False):
    """His window drawn over the background so the glass, curtains and his silhouette all fit its frame, lights off or on."""
    Q = [M(*p) for p in GLASS]
    def qp(u, v):  # a point inside the glass, u across and v down
        top = (Q[0][0] + (Q[1][0] - Q[0][0]) * u, Q[0][1] + (Q[1][1] - Q[0][1]) * u)
        bot = (Q[3][0] + (Q[2][0] - Q[3][0]) * u, Q[3][1] + (Q[2][1] - Q[3][1]) * u)
        return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)
    c.poly(d, Q, (255, 226, 152) if lit else (24, 30, 60), outline=None)
    if lit: c.poly(d, [qp(0.1, 0), qp(0.9, 0), qp(0.75, 1), qp(0.25, 1)], (255, 238, 190), outline=None)  # lamp glow
    if man > 0.02:  # one of our characters, in shadow: big round head, shirt, stick arms; the sill hides his legs
        lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0))
        hx, hy = qp(0.31, 0.32); sc = (qp(0, 1)[1] - qp(0, 0)[1]) / 470  # chest-up, like a person standing at a window
        guy(ImageDraw.Draw(lay), hx, hy + 347 * sc, s=sc, la=-6, ra=6, face='flat', t=1.0)
        mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon([(P(x), P(y)) for x, y in Q], fill=255)
        alpha = ImageChops.multiply(lay.getchannel('A'), mask).point(lambda v: int(v * 0.95 * min(1, man)))
        sil = Image.new('RGBA', lay.size, (34, 26, 38, 255)); sil.putalpha(alpha)
        d._image.alpha_composite(sil)
        if eyes:
            for sx in (-28, 28): circ(d, hx + sx * sc, hy + 2 * sc, 5.5 * sc * 1.6, fill=(255, 250, 230), outline=None, w=0)
    cur, tie = ((236, 160, 84), (190, 110, 50)) if lit else ((44, 44, 76), (34, 34, 60))
    for side in (0, 1):  # tied-back curtains, inside the glass on both sides
        f = (lambda u: u) if side == 0 else (lambda u: 1 - u)
        pts = [qp(f(0), 0), qp(f(0.2), 0), qp(f(0.13), 0.32), qp(f(0.07), 0.56), qp(f(0.13), 1), qp(f(0), 1)]
        c.poly(d, pts, cur, 4)
        line(d, [qp(f(0.0), 0.56), qp(f(0.09), 0.56)], 7, tie)
    line(d, [qp(0.51, 0), qp(0.51, 1)], 14, (96, 100, 116))  # middle bar, in front of him
    c.poly(d, Q, None, 6)

def scene(d, i, t, T):
    g, pp, f, M = T['segs'], pops(i, T), face(T, t), c.MAP
    tg = T['start'] + t
    if i == 0:
        cx, cy = M[0](800, 669)
        if int(t * 2.5) % 2 == 0: circ(d, cx, cy, 30, fill=(255, 60, 60, 110), outline=None, w=0)
        circ(d, cx, cy, 14, fill=RED, outline=None, w=0)
        girl(d, 300, 1560, s=1.35, la=-20, ra=20, look=1, face=f, t=t)
        starburst(d, 800, 470, min(1, pop(t, pp[0])), 'CLICK!')
    elif i <= 3:
        on = i == 3 and t > pp[0]
        cx, cy = M[0](806, 406)
        if i == 3:
            walk = min(1, max(0, (t - g[1]['t0']) / (g[1]['t1'] - g[1]['t0'])))
            sw = math.sin(t * 14) * 20 if 0 < walk < 1 else 0
            gx = 200 + 440 * walk
            if on:  # the beam goes behind her and lands on her body, never across her face
                by = 960 - 0.95 * 175
                for k_, a in ((1.0, 34), (0.6, 30)):
                    d.polygon([(P(cx), P(cy)), (P(gx - 110 * k_), P(by - 40 * k_)), (P(gx + 110 * k_), P(by + 90 * k_))], fill=(255, 60, 60, a))
            p = girl(d, gx, 960, s=0.95, la=-10 - sw, ra=10 + sw, ll=-6 + sw, rl=6 - sw, look=1, face=f, t=t, pj=True)
        elif i == 2:
            p = girl(d, 200, 960, s=0.95, la=-10, ra=125 + 25 * math.sin(t * 16), look=1, face=f, t=t, pj=True)
        else:
            p = girl(d, 200, 960, s=0.95, la=-20, ra=20, look=1, face=f, t=t, pj=True)
        circ(d, cx, cy, 12, fill=RED if (on or int(t * 2.5) % 2 == 0) else (90, 20, 30), outline=None, w=0)
        turn = min(1, pop(t, pp[0] + 0.05, 0.45)) if on else 0
        cam_closeup(d, 470, 1420, turn + (0.06 * math.sin(t * 2.2) if on else 0), t, on)
        rec(d, 72, 1072, tg)
        if on: starburst(d, 880, 1200, min(1, pop(t, pp[0])), 'WHIRR!')
    elif i in (4, 5):
        nx, ny = M[0](575, 560) if i == 4 else M[0](560, 560)
        p = girl(d, 250, 1610, s=1.3, la=-20, ra=150 if i == 4 and t < pp[1] + 0.4 else 20, look=1, face=f, t=t, pj=i == 5)
        k = min(1, pop(t, pp[0])) if i == 4 else 1
        note(d, nx, ny, k, lines2=pop(t, pp[0]) if i == 5 else 0, scribble=i == 5)
        if i == 5: starburst(d, 840, 1180, min(1, pop(t, pp[0])) * 0.8, '?!', YEL)
    elif i == 6:
        x0, y0, x1, y1 = 110, 470, 970, 1250
        d.polygon([(P(x0), P(y0)), (P(x1), P(y0 + 20)), (P(x1 - 10), P(y1)), (P(x0 + 12), P(y1 - 14))], fill=(252, 250, 236), outline=INK, width=P(8))
        ctext(d, 540, 600, 'PLEASE MOVE', 74, NOTE_INK); ctext(d, 540, 690, 'YOUR CAMERA.', 74, NOTE_INK)
        words = ["I'M", 'NOT', 'WATCHING', 'YOU.']
        for j, w_ in enumerate(words):
            k = pop(t, pp[j], 0.2)
            if k > 0.05:
                jit = 3 * math.sin(t * 40 + j)
                ctext(d, 540 + jit, 850 + j * 100, w_, 92 * min(k, 1.15), MARKER, stroke=2, sc=(120, 10, 20))
        girl(d, 860, 1700, s=1.0, la=-30, ra=30, look=-1, face=f, t=t, pj=True)
    elif i == 7:
        his_window(d, M[0], False, t)  # his light is still off: it comes on at 2am
        for j, (bx, by) in enumerate(((640, 800), (900, 800))):
            x, y = M[0](bx, by); wall_cam(d, x, y, 1.7 * min(1, pop(t, pp[j])), t + j, face=-1)
            if t > pp[j]: starburst(d, x, y - 150, min(1, pop(t, pp[j])) * 0.6, 'CLICK!')
        girl(d, 230, 1620, s=1.2, la=-20, ra=20, look=1, face=f, t=t, pj=True)
    else:
        for j, (bx, by) in enumerate(((640, 800), (900, 800))):  # his two cameras stay in view while he stares
            wall_cam(d, *M[0](bx, by), 1.7, t + j, face=-1)
        lit = t >= pp[1]
        his_window(d, M[0], lit, t, man=pop(t, g[1]['t0'], 0.5) if lit else 0,
                   eyes=g[2]['t0'] - 0.2 < t and int(t * 1.3) % 4 != 3)  # staring, blinking now and then
        sign(d, 820, 1120, '2:00 AM', min(1, pop(t, pp[0])), 54, INK, (255, 80, 80))
        girl(d, 320, 1660, s=1.0, la=-55, ra=55, look=1, face=f, t=t, pj=True)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .7), (1, .8), (2, .7), (3, .3), (3, .9), (4, .9), (5, .9), (6, .95), (7, .9), (8, .5), (8, .99)])
