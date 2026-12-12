"""The Star That Knew My Name, Part 1 (comic style). Usage: make.py preview | render [--force]
Parts 2 and 3 import the helpers below (star, morse, glow, scope, silhouette, plaque, clipped)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1050, 2: 1050}
PART, HOOK, END_CARD, END_Y = 1, ['A STAR SPELLED', 'MY NAME'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('curious', "I'm the night operator at a mountain observatory."), ('curious', 'Just me and the biggest telescope in the state.')],
    [('confused', 'Last night at 2:40 AM, a new star showed up over the next ridge.'), ('confused', "It's not on any chart.")],
    [('creeped out', 'Then it started blinking.'), ('creeped out', 'Short, short, short, short.'), ('creeped out', 'Short, long.')],
    [('dramatic whisper', 'I know Morse code.'), ('dramatic whisper', 'It was spelling something.')],
    [('scared', 'H. A. L. E.')],
    [('gasps', 'It was spelling my name.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
STAR = (700, 640)        # the star in obs_ridge_night: low, just right of the ridge's highest point (background coordinates)
EYEPIECE = (820, 800)    # the telescope's lower end in obs_dome_night
CODES = {'H': '....', 'A': '.-', 'L': '.-..', 'E': '.', 'P': '.--.', 'R': '.-.', 'O': '---', 'U': '..-', 'D': '-..', 'F': '..-.', 'Y': '-.--'}
GOLD = (255, 236, 170)
VEST = (40, 46, 60)

# ---------- helpers (parts 2 and 3 import these) ----------
def clipped(d, box, fn):
    """Draw fn(layer_draw) on its own layer, cut to box, then lay it on the frame."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); r = fn(ImageDraw.Draw(lay))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return r

def glow(d, x, y, r, col=GOLD, k=1.0):
    """A soft round glow (blended, so it doesn't punch a disc into the sky)."""
    if k <= 0.02: return
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, 'RGBA')
    for j in range(8):
        rr = r * (1 - j / 9)
        ld.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=col + (int(38 * k),))
    d._image.alpha_composite(lay)

def star(d, x, y, k=1.0, on=True, size=1.0):
    """The bright star: a glow, four rays and a white core. on=False: just a faint dot (between blinks)."""
    if k <= 0.02: return
    s = size * k
    if not on:
        circ(d, x, y, 5 * s, fill=(150, 150, 170), outline=None, w=0); return
    glow(d, x, y, 90 * s)
    for a in range(4):
        ang = math.radians(a * 90 + 45 * (a % 2 == 1) * 0)
        dx, dy = math.cos(math.radians(a * 90)), math.sin(math.radians(a * 90))
        line(d, [(x - dx * 70 * s, y - dy * 70 * s), (x + dx * 70 * s, y + dy * 70 * s)], 5 * s, GOLD)
    circ(d, x, y, 16 * s, fill=WHITE, outline=GOLD, w=4 * s)

def morse(d, x, y, code, n=None, size=26):
    """Morse marks centred on x: dots and dashes in yellow; n = how many have popped on so far."""
    code = code if n is None else code[:n]
    full = sum(size * (2.4 if m == '-' else 0.9) + size * 0.6 for m in code)
    cx = x - full / 2
    for m in code:
        w = size * (2.4 if m == '-' else 0.9)
        if m == '-': rrect(d, cx, y - size * 0.42, cx + w, y + size * 0.42, r=size * 0.4, fill=YEL, w=5)
        elif m == '.': circ(d, cx + w / 2, y, size * 0.45, fill=YEL, w=5)
        cx += w + size * 0.6

def letters(d, x, y, word, n, size=120, gap=1.15, codes=True, k_last=1.0):
    """Big letters spaced across x, the first n shown, each with its Morse code under it."""
    xs = [x + (j - (len(word) - 1) / 2) * size * gap for j in range(len(word))]
    for j in range(min(n, len(word))):
        if word[j] == ' ': continue
        k = k_last if j == n - 1 else 1
        if k <= 0.05: continue
        ctext(d, xs[j], y, word[j], size * k, YEL, stroke=6, sc=INK)
        if codes: morse(d, xs[j], y + size * 0.85, CODES[word[j]], size=size * 0.2)

def silhouette(d, x, y, s, t, ra=18, la=-18, box=None, scope_raise=0.0):
    """A far-away figure: drawn with guy(), then filled solid dark so there is never a face. scope_raise 0..1 lifts a small telescope to his eye."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    p = c.guy(ld, x, y, s=s, t=t, ra=ra, la=la, face='flat')
    if scope_raise > 0.02:
        hx, hy = p['head']; u = scope_raise
        ex, ey = hx + 10 * s, hy + (1 - u) * 160 * s  # the scope travels up to his eye, pointed at us
        line(ld, [p['rh'], (ex, ey)], 12 * s)
    a = lay.getchannel('A')
    lay = Image.new('RGBA', lay.size, (16, 14, 22, 255)); lay.putalpha(a)
    if scope_raise > 0.02:  # the lens facing us stays visible on the dark shape: a grey rim and a glint
        ld = ImageDraw.Draw(lay)
        circ(ld, ex, ey, 40 * s, fill=(16, 14, 22), outline=(120, 130, 150), w=7 * s)
        circ(ld, ex, ey, 22 * s, fill=(40, 50, 70), outline=None, w=0)
        circ(ld, ex - 9 * s, ey - 9 * s, 7 * s, fill=WHITE, outline=None, w=0)
    if box:
        mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(v) for v in box], fill=255)
        lay.putalpha(Image.composite(a, mask, mask))
    d._image.alpha_composite(lay)
    return p

def scope(d, box, cx, cy, r):
    """Looking through the telescope: black all round a circle, a thin ring and crosshair."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rectangle([P(v) for v in box], fill=(6, 6, 10, 255))
    ld.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=(0, 0, 0, 0))
    d._image.alpha_composite(lay)
    d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], outline=(70, 80, 100), width=P(10))
    for a, b in (((cx - r * 0.95, cy), (cx - r * 0.75, cy)), ((cx + r * 0.75, cy), (cx + r * 0.95, cy)),
                 ((cx, cy - r * 0.95), (cx, cy - r * 0.75)), ((cx, cy + r * 0.75), (cx, cy + r * 0.95))):
        line(d, [a, b], 4, (120, 130, 150))

def notepad(d, x, y, rows, k=1.0, w=300, h=220):
    """A little notepad: rows is a list of (text, colour)."""
    if k <= 0.05: return
    w, h = w * k, h * k
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=10 * k, fill=(250, 246, 228), w=6 * k)
    for j in range(3): line(d, [(x - w / 2 + 14 * k, y - h / 2 + (j + 1) * h / 4), (x + w / 2 - 14 * k, y - h / 2 + (j + 1) * h / 4)], 2 * k, (170, 190, 220))
    for j, (tx, col) in enumerate(rows):
        ctext(d, x, y - h / 2 + (j + 0.6) * h / 3.2, tx, 40 * k, col)

def hale(d, x, y, s, t, f, **kw):
    """Hale on the night shift: grey shirt; a dark vest drawn over it would cover his arms, so the shirt stays as cast."""
    return c.cast(d, 'hale', x, y, s=s, t=t, face=f, **kw)

def hale_close(d, box, x, head_y, s, t, f, **kw):
    """Hale close up, head and shoulders, cut to his panel."""
    return clipped(d, box, lambda ld: c.cast(ld, 'hale', x, head_y + 335 * s, s=s, t=t, face=f, **kw))

def led(d, x, y, txt, k=1):
    if k <= 0.05: return
    w = c.ctw(txt, 54 * k) / 2 + 30 * k
    rrect(d, x - w, y - 46 * k, x + w, y + 46 * k, r=12 * k, fill=(20, 20, 26), w=6 * k)
    ctext(d, x, y, txt, 54 * k, (255, 70, 60))

# ---------- this part ----------
RIDGE_TOP = (TOP, 'obs_ridge_night', (650, 760), None, 1.6)
DOME_BOT = (BOT, 'obs_dome_night', (800, 850), None, 1.3)

def panels(i, t, T):
    if i in (0, 2): return [RIDGE_TOP, DOME_BOT] if i == 0 else [RIDGE_TOP, (BOT, 'obs_dome_night', (800, 850), None, 1.3)]
    if i == 1: return [(ONE, 'obs_ridge_night', (600, 800))]
    if i == 3: return [(ONE, 'obs_dome_night', (500, 900))]
    if i == 4: return [(ONE, 'obs_ridge_night', (650, 700), None, 1.6)]
    return [(ONE, 'obs_dome_night', (780, 820), None, 1.6)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][4][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][7][0], g[1]['words'][4][0]],
            lambda: [w[0] for w in g[1]['words']] + [w[0] for w in g[2]['words']],
            lambda: [g[0]['words'][2][0], g[1]['words'][3][0]],
            lambda: [w[0] for w in g[0]['words']],
            lambda: [g[0]['words'][3][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i in (2, 4): return [(p, 'beep') for p in pp]
    return {5: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

def blink_on(T, t, segs):
    """The star is lit while a blinked word is being said, dim between."""
    return any(a - 0.05 <= t <= b + 0.05 for sg in segs for a, b in T['segs'][sg]['words'])

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the new star over the ridge, its Morse and H A L E under it; below, Hale jerking back from the eyepiece
        sx, sy = c.MAP[0](*STAR)
        star(d, sx, sy, on=(t % 0.6) < 0.38)
        morse(d, sx, sy + 95, '.... .- .-.. .', size=24)
        letters(d, sx, sy + 165, 'HALE', 4, size=64, codes=False)
        ex, ey = c.MAP[1](*EYEPIECE)
        hale(d, ex + 90, ey + 435 + 10, 1.3, t + 0.5, f, look=-1, lean=14 * max(0, 1 - t / 0.6), la=-75, ra=15)
        if t > pp[0]: sign(d, 300, 1730 - 60, 'BIGGEST TELESCOPE', min(1, pop(t, pp[0])), 40, YEL, INK)
    elif i == 1:
        # 2:40 AM: a new star pops up over the ridge; it's on no chart
        sx, sy = c.MAP[0](*STAR)
        if t > pp[0]: led(d, 290, 560, '2:40 AM', min(1, pop(t, pp[0])))
        if t > pp[1]: star(d, sx, sy, min(1, pop(t, pp[1], 0.4)))
        if t > pp[2]:
            k = min(1, pop(t, pp[2]))
            notepad(d, 760, 1000, [('STAR CHART', INK), ('NOT ON IT', RED)], k, w=340)
    elif i == 2:
        # it blinks: dots and a dash pop under it, word by word; Hale stares
        sx, sy = c.MAP[0](*STAR)
        star(d, sx, sy, on=t < g[1]['t0'] - 0.1 or blink_on(T, t, (1, 2)))
        n = sum(1 for p in pp if t >= p)
        code = '....' + ' ' + '.-'
        shown = code[:n + (1 if n > 4 else 0)]
        morse(d, sx, sy + 120, shown, size=30)
        hale_close(d, BOT, 540, 1420, 2.1, t, f, look=0, la=-10, ra=10)
    elif i == 3:
        # he knows Morse: writes the marks down; it's spelling something
        p = hale(d, 380, 1700, 1.3, t, f, look=1, la=-20, ra=-80)
        if t > pp[0]: notepad(d, 680, 1250, [('.... .-', INK), ('?', RED)], min(1, pop(t, pp[0])))
        if t > pp[1]: starburst(d, 800, 520, min(1, pop(t, pp[1])) * 0.7, '???')
    elif i == 4:
        # H. A. L. E.: the star blinks each letter and it pops on, big, with its code
        sx, sy = c.MAP[0](*STAR)
        star(d, sx, sy, on=blink_on(T, t, (0,)))
        n = sum(1 for p in pp if t >= p)
        last = pop(t, pp[n - 1]) if n else 0
        letters(d, 540, 1220, 'HALE', n, size=170, k_last=min(1, last))
    else:
        # his own name: Hale close up, shocked
        hale_close(d, ONE, 560, 1300, 2.3, t, f, look=0, la=-20, ra=20)
        letters(d, 540, 420, 'HALE', 4, size=80, codes=False)
        if t > pp[0]: starburst(d, 840, 1000 - 40, min(1, pop(t, pp[0])) * 0.6, 'ME?!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .7), (1, .9), (2, .6), (2, .99), (3, .9), (4, .5), (4, .99), (5, .99)])
