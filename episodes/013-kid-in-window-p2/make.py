"""The Kid in the Window, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, random, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('p1', os.path.join(HERE, '..', '013-kid-in-window-p1', 'make.py'))
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)  # Part 1's boy and lit window

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1050, 2: 1420, 3: 1050}
PART, HOOK, END_CARD, END_Y = 2, ['THE WINDOWS WERE', 'BOARDED FROM INSIDE'], 'FOLLOW FOR PART 3', 1010
SCENES = [
    [('nervous', "So a little boy waves at me every night from a house that's been empty for twenty years."),
     ('nervous', 'And last night, he waved me over.')],
    [('determined', 'So this morning, I walked across the street.')],
    [('creeped out', 'The front door was chained shut.'), ('creeped out', 'Every window was boarded up.'), ('dramatic whisper', 'From the inside.')],
    [('dramatic whisper', 'Through a gap in the boards, I could see his room.'), ('dramatic whisper', 'A tiny bed.'), ('dramatic whisper', 'A little lamp.')],
    [('gasps', 'And taped to the wall, a drawing of my window.'), ('gasps', 'With me in it.')],
    [('scared', 'And in the drawing, someone was standing behind me.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
# old_house_day, background coordinates: glass of each window, the door, the porch roof
UL, UR, PL, PR = (387, 452, 463, 602), (615, 452, 690, 602), (302, 755, 381, 900), (698, 755, 777, 900)
DOOR = (490, 780, 588, 982)
WINF = (425, 527)  # focus on his window (upstairs left)

def panels(i, t, T):
    g = T['segs']
    if i == 0:
        low = (BOT, 'old_house_night', p1.WIN, None, 1.7) if t >= g[1]['t0'] - 0.15 else (BOT, 'old_house_day', (540, 930), None, 2.0)
        return [(TOP, 'old_house_day', (540, 620)), low]
    if i == 1: return [(ONE, 'old_house_day', (540, 1000))]
    if i == 2: return [(ONE, 'old_house_day', (540, 820), None, 2.0)]
    if i == 3: return [(TOP, 'old_house_day', WINF, None, 3.0), (BOT, 'boy_room_day', (540, 1060))]
    if i == 4: return [(ONE, 'boy_room_day', (540, 760), None, 1.12)]
    return [(TOP, 'boy_room_day', (470, 520), None, 1.3), (BOT, 'old_house_day', WINF, None, 2.2)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][14][0], g[1]['words'][0][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][3][0], g[2]['words'][2][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][2][0], g[2]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][1][0]],
            lambda: [g[0]['words'][4][0], g[0]['words'][7][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 1: return [(0.25 + 0.45 * k, 'step') for k in range(5)]
    return {0: lambda: [(pp[1], 'whoosh')], 2: lambda: [(pp[0], 'step')], 3: lambda: [(pp[0], 'creak')],
            5: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
WOOD = [(112, 92, 74), (98, 80, 64), (122, 100, 80), (90, 74, 60), (106, 88, 70)]

def clipped(d, box, fn):
    """Draw fn(layer_draw) on its own layer, cut to box (a panel), then lay it on the frame."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); r = fn(ImageDraw.Draw(lay))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return r

def boarded(d, M, g, gap=None, seed=0, pan=ONE):
    """A window boarded up from the INSIDE: planks behind the glass, the white window frame and muntins in front of them."""
    x0, y0 = M(g[0], g[1]); x1, y1 = M(g[2], g[3]); w, h = x1 - x0, y1 - y0
    rnd = random.Random(seed)
    def body(ld):
        ld.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(20, 18, 20))
        n = 5; ph = h / n
        for j in range(n):
            if j == gap:
                ld.rectangle([P(x0), P(y0 + j * ph + ph * 0.1), P(x1), P(y0 + (j + 1) * ph - ph * 0.1)], fill=(52, 40, 34))
                continue
            a, b = rnd.uniform(-0.1, 0.1) * ph, rnd.uniform(-0.1, 0.1) * ph
            top, bot = y0 + j * ph + ph * 0.06, y0 + (j + 1) * ph - ph * 0.06
            c.poly(ld, [(x0 - 5, top + a), (x1 + 5, top + b), (x1 + 5, bot + b), (x0 - 5, bot + a)], WOOD[(j + seed) % 5], max(2, w * 0.018))
            for nx in (x0 + w * 0.12, x1 - w * 0.12):
                circ(ld, nx, (top + bot) / 2 + (a if nx < x0 + w / 2 else b), max(2, w * 0.022), fill=(60, 60, 66), outline=None, w=0)
        fw = max(3, w * 0.05)  # the window's own frame, in front of the boards
        line(ld, [(x0 + w / 2, y0), (x0 + w / 2, y1)], fw, (226, 222, 214))
        line(ld, [(x0, y0 + h * 0.47), (x1, y0 + h * 0.47)], fw, (226, 222, 214))
        line(ld, [(x0 + w * 0.12, y0 + h * 0.08), (x0 + w * 0.32, y0 + h * 0.03)], max(2, w * 0.02), (200, 210, 225))  # glint on the glass
    cb = (max(x0, pan[0]), max(y0, pan[1]), min(x1, pan[2]), min(y1, pan[3]))
    if cb[2] > cb[0] and cb[3] > cb[1]: clipped(d, cb, body)
    return (x0, y0, x1, y1)

def all_boarded(d, M, gap=None, pan=ONE):
    for k, gl in enumerate((UL, UR, PL, PR)): boarded(d, M, gl, gap if gl == UL else None, seed=k, pan=pan)

def chain(d, M, k=1):
    """A chain crossed over the front door, with a padlock where it crosses."""
    if k <= 0.05: return
    x0, y0 = M(DOOR[0], DOOR[1]); x1, y1 = M(DOOR[2], DOOR[3]); w = x1 - x0
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.5
    r = w * 0.07 * k
    for (ax, ay), (bx, by) in (((x0 - w * 0.05, y0 + (y1 - y0) * 0.3), (x1 + w * 0.05, y0 + (y1 - y0) * 0.7)),
                               ((x1 + w * 0.05, y0 + (y1 - y0) * 0.3), (x0 - w * 0.05, y0 + (y1 - y0) * 0.7))):
        n = 9
        for j in range(n + 1):
            u = j / n; px, py = ax + (bx - ax) * u, ay + (by - ay) * u
            px, py = cx + (px - cx) * k, cy + (py - cy) * k
            if j % 2: d.ellipse([P(px - r * 0.5), P(py - r), P(px + r * 0.5), P(py + r)], outline=INK, width=P(max(4, r * 0.75)))
            else: d.ellipse([P(px - r), P(py - r * 0.55), P(px + r), P(py + r * 0.55)], outline=INK, width=P(max(4, r * 0.75)))
        for j in range(n + 1):
            u = j / n; px, py = ax + (bx - ax) * u, ay + (by - ay) * u
            px, py = cx + (px - cx) * k, cy + (py - cy) * k
            if j % 2: d.ellipse([P(px - r * 0.5), P(py - r), P(px + r * 0.5), P(py + r)], outline=(170, 174, 182), width=P(max(2, r * 0.35)))
            else: d.ellipse([P(px - r), P(py - r * 0.55), P(px + r), P(py + r * 0.55)], outline=(170, 174, 182), width=P(max(2, r * 0.35)))
    lw = w * 0.32 * k  # padlock
    d.arc([P(cx - lw * 0.32), P(cy - lw * 0.75), P(cx + lw * 0.32), P(cy - lw * 0.05)], 180, 360, fill=INK, width=P(max(4, lw * 0.16)))
    d.arc([P(cx - lw * 0.32), P(cy - lw * 0.75), P(cx + lw * 0.32), P(cy - lw * 0.05)], 180, 360, fill=(170, 174, 182), width=P(max(2, lw * 0.08)))
    rrect(d, cx - lw * 0.5, cy - lw * 0.3, cx + lw * 0.5, cy + lw * 0.45, r=lw * 0.1, fill=(214, 170, 60), w=max(3, lw * 0.06))
    circ(d, cx, cy + lw * 0.05, lw * 0.08, fill=INK, outline=None, w=0)

def gap_view(d, box, top_h=170, bot_h=150):
    """Looking through a gap between boards: dark planks across the top and bottom of the panel, lit edge on the gap side."""
    x0, y0, x1, y1 = box
    for j, (a, b, edge) in enumerate(((y0, y0 + top_h, 'bot'), (y1 - bot_h, y1, 'top'))):
        pts = []; n = 9
        ye = b if edge == 'bot' else a
        for k in range(n + 1):
            jag = (14 if k % 2 else -10) + (k * 7 % 5)
            pts.append((x0 + (x1 - x0) * k / n, ye + (jag if edge == 'bot' else -jag)))
        far = a if edge == 'bot' else b
        c.poly(d, [(x0, far)] + pts + [(x1, far)], (66, 52, 42), 8)
        mid = (a + b) / 2
        line(d, [(x0, mid), (x1, mid)], 6, (40, 32, 28))
        for nx in (x0 + 90, x1 - 90): circ(d, nx, (far + mid) / 2, 9, fill=(120, 120, 128), w=3)

def girl_close(d, box, x, head_y, s, t, f, look=-1, la=-20, ra=20):
    """Mia (day clothes) close up, head and shoulders, cut to her panel."""
    return clipped(d, box, lambda ld: c.cast(ld, 'mia', x, head_y + 335 * s, s=s, look=look, face=f, t=t, la=la, ra=ra))

def crayon(d, pts, w, col, seed=0, passes=2):
    rnd = random.Random(seed)
    for _ in range(passes):
        line(d, [(x + rnd.uniform(-w * 0.35, w * 0.35), y + rnd.uniform(-w * 0.35, w * 0.35)) for x, y in pts], w, col)

def drawing(d, cx, cy, sc, t, k=1, figure=0.0, ring=0.0):
    """The boy's crayon drawing, taped to his wall: Mia's lit window at night, Mia in lavender pyjamas with her pink clip, waving.
    figure (0..1): the dark someone standing behind her, scribbled in. ring (0..1): a red circle around her."""
    if k <= 0.05: return
    W2, H2 = 250 * sc * k, 320 * sc * k
    ang = math.radians(-3)
    def R(u, v):  # paper point (-1..1) to screen, paper slightly tilted
        px, py = u * W2, v * H2
        return (cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang))
    c.poly(d, [(cx + 10 * sc, cy + 14 * sc) for _ in range(0)] + [R(-1, -1), R(1, -1), R(1, 1), R(-1, 1)], (250, 244, 226), 6 * sc * k)
    q = sc * k
    pts = [R(u, v) for u, v in ((-0.92, -0.92), (0.92, -0.92), (0.92, 0.92), (-0.92, 0.92))]
    c.poly(d, pts, (58, 74, 160), 0, outline=None)  # night sky: blue crayon wash around the window
    for j in range(16):
        v = -0.9 + j * 0.12
        crayon(d, [R(-0.9, v), R(0.9, v + 0.1)], 7 * q, (44, 58, 136), seed=j, passes=1)
    for u, v in ((-0.75, -0.8), (0.72, -0.78), (-0.78, 0.2), (0.76, 0.35), (0.7, -0.2), (-0.7, 0.75)):
        sx, sy = R(u, v); circ(d, sx, sy, 9 * q, fill=(255, 226, 90), outline=None, w=0)
    c.poly(d, [R(-0.55, -0.7), R(0.55, -0.7), R(0.55, 0.6), R(-0.55, 0.6)], (255, 232, 150), 0, outline=None)  # the lit window
    crayon(d, [R(-0.55, -0.7), R(0.55, -0.7), R(0.55, 0.6), R(-0.55, 0.6), R(-0.55, -0.7)], 12 * q, (40, 90, 200), seed=2)
    crayon(d, [R(0, -0.7), R(0, -0.42)], 9 * q, (40, 90, 200), seed=3)
    if figure > 0.02:  # the someone: a tall dark silhouette just behind her right shoulder, no face, darkening in
        def fig(ld):
            hx2, hy2 = R(0.1, -0.5)
            body = [R(-0.06, -0.38), R(0.26, -0.38), R(0.32, 0.0), R(0.3, 0.58), R(-0.08, 0.58), R(-0.1, 0.0)]
            ld.polygon([(P(x), P(y)) for x, y in body], fill=(22, 20, 26))
            ld.ellipse([P(hx2 - 38 * q), P(hy2 - 44 * q), P(hx2 + 38 * q), P(hy2 + 44 * q)], fill=(22, 20, 26))
            for j in range(10):  # crayon strokes poking out of the edges
                v = -0.3 + j * 0.09
                crayon(ld, [R(-0.1, v), R(0.32, v + 0.04)], 8 * q, (22, 20, 26), seed=40 + j, passes=1)
        lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); fig(ImageDraw.Draw(lay))
        lay.putalpha(lay.getchannel('A').point(lambda a: int(a * min(1, figure))))
        d._image.alpha_composite(lay)
    # Mia, in front: brown hair, pink clip, lavender pyjamas, one arm up waving
    hx, hy = R(-0.18, -0.3)
    crayon(d, [R(-0.32, -0.36), R(-0.34, -0.06), R(-0.02, -0.06), R(-0.04, -0.36)], 18 * q, (120, 72, 40), seed=5)  # hair
    circ(d, hx, hy, 40 * q, fill=(250, 210, 180), outline=(150, 90, 60), w=5 * q)
    circ(d, hx + 30 * q, hy - 30 * q, 11 * q, fill=(240, 90, 140), outline=None, w=0)  # pink clip
    circ(d, hx - 13 * q, hy - 4 * q, 4 * q, fill=INK, outline=None, w=0); circ(d, hx + 13 * q, hy - 4 * q, 4 * q, fill=INK, outline=None, w=0)
    d.arc([P(hx - 14 * q), P(hy + 2 * q), P(hx + 14 * q), P(hy + 20 * q)], 20, 160, fill=INK, width=P(4 * q))
    c.poly(d, [R(-0.3, -0.16), R(-0.06, -0.16), R(-0.02, 0.4), R(-0.34, 0.4)], (190, 160, 230), 5 * q, outline=(130, 100, 180))
    crayon(d, [R(-0.32, -0.12), R(-0.48, -0.42)], 9 * q, (150, 90, 60), seed=6)  # waving arm
    crayon(d, [R(-0.04, -0.12), R(0.04, 0.12)], 9 * q, (150, 90, 60), seed=7)
    crayon(d, [R(-0.24, 0.4), R(-0.24, 0.56)], 9 * q, (130, 100, 180), seed=8); crayon(d, [R(-0.1, 0.4), R(-0.1, 0.56)], 9 * q, (130, 100, 180), seed=9)
    for u, v in ((-1, -1), (1, -1)):  # tape on the top corners
        tx, ty = R(u * 0.86, v * 0.98)
        c.poly(d, [(tx - 44 * q, ty - 16 * q), (tx + 44 * q, ty - 16 * q), (tx + 44 * q, ty + 16 * q), (tx - 44 * q, ty + 16 * q)], (236, 228, 190), 3 * q)
    if ring > 0.02:
        e = 0.3 + 0.1 * ring
        d.arc([P(hx - 140 * q * e * 2.4), P(hy - 120 * q * e * 2), P(hx + 140 * q * e * 2.4), P(hy + 260 * q * e * 2)], -90, -90 + 360 * ring, fill=RED, width=P(12 * q))
    return R

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the empty house by day, every window boarded behind the glass, a chain on the door; Mia stares up at it
        all_boarded(d, c.MAP[0], pan=TOP); chain(d, c.MAP[0])
        if t < g[1]['t0'] - 0.15:
            all_boarded(d, c.MAP[1], pan=BOT); chain(d, c.MAP[1])
            girl_close(d, BOT, 540, 1500, 2.2, t + 0.5, f, look=0, la=-25, ra=25)
            if t > pp[0]: sign(d, 300, 262, 'EMPTY 20 YEARS', min(1, pop(t, pp[0])), 46, RED, WHITE)
        else:  # last night, from her window: his lamp, and he waved her over
            p1.window(d, c.MAP[1], t, wave='beckon', face='smile')
            sign(d, 250, 1640, 'LAST NIGHT', min(1, pop(t, pp[1])), 50, YEL, INK)
            if t > pp[2]: sign(d, 790, 1640, 'COME OVER', min(1, pop(t, pp[2])), 50, RED, WHITE)
    elif i == 1:
        # morning: she crosses the street to the house, coffee-free and determined
        all_boarded(d, c.MAP[0]); chain(d, c.MAP[0])
        u = min(1, t / max(0.1, T['dur'] - 0.4))
        x = 880 - 300 * u; sw = math.sin(t * 9)
        c.cast(d, 'mia', x, 1790 - 6 * abs(sw), s=1.15, look=-1, face=f, t=t, la=-18 + 24 * sw, ra=18 - 24 * sw, ll=-10 * sw, rl=10 * sw)
        if t > pp[0]: sign(d, 300, 1240, 'THIS MORNING', min(1, pop(t, pp[0])), 50, YEL, INK)
    elif i == 2:
        # the porch close: chain and padlock; boards behind every pane; FROM THE INSIDE
        M = c.MAP[0]
        all_boarded(d, M)
        chain(d, M, min(1, pop(t, pp[0])) if t > pp[0] else 0)
        if t > pp[0]: starburst(d, 540, 760 if t < pp[1] else -999, min(1, pop(t, pp[0])) * 0.7, 'CHAINED')
        if t > pp[1]:
            k = min(1, pop(t, pp[1]))
            for gl in (UL, UR, PL, PR):
                x0, y0 = M(gl[0], gl[1]); x1, y1 = M(gl[2], gl[3])
                d.rectangle([P(x0 - 6), P(y0 - 6), P(x1 + 6), P(y1 + 6)], outline=YEL, width=P(10 * k))
        if t > pp[2]: sign(d, 540, 1640, 'FROM THE INSIDE', min(1, pop(t, pp[2])), 66, RED, WHITE)
    elif i == 3:
        # top: Mia up on the porch roof, her eye to the gap in his boarded window; bottom: what she sees through the gap
        M = c.MAP[0]
        for k, gl in enumerate((UR, PL, PR)): boarded(d, M, gl, seed=k + 1, pan=TOP)
        box = boarded(d, M, UL, gap=2, seed=0, pan=TOP)
        girl_close(d, TOP, 820, 560, 1.9, t, f, look=-1, la=-140, ra=10)
        if t > pp[0]:
            k = min(1, pop(t, pp[0])); gy = box[1] + (box[3] - box[1]) * 0.5
            d.ellipse([P(box[0] - 20), P(gy - 60 * k), P(box[2] + 20), P(gy + 60 * k)], outline=YEL, width=P(10))
        gap_view(d, BOT, 200, 150)
        if t > pp[1]: sign(d, 380, 1330, 'TINY BED', min(1, pop(t, pp[1])), 50, YEL, INK)
        if t > pp[2]: sign(d, 840, 1300 - 120, 'LITTLE LAMP', min(1, pop(t, pp[2])), 46, YEL, INK)
    elif i == 4:
        # his wall through the gap: the crayon drawing pops on; then she sees herself in it
        gap_view(d, ONE, 150, 150)
        if t > pp[0]:
            drawing(d, 540, 700, 1.0, t, min(1, pop(t, pp[0], 0.35)), ring=min(1, (t - pp[1]) / 0.4) if t > pp[1] else 0)
        if t > pp[1]: sign(d, 830, 1280, 'ME?!', min(1, pop(t, pp[1])), 70, RED, WHITE)
    else:
        # top: the drawing, close; someone scribbles in behind her. bottom: Mia at the boards, scared
        k = min(1, (t - pp[0]) / 0.9) if t > pp[0] else 0
        drawing(d, 540, 700, 0.85, t, figure=k)
        if t > pp[1]: starburst(d, 860, 560, min(1, pop(t, pp[1])) * 0.6, 'WHO?')
        all_boarded(d, c.MAP[1], gap=2, pan=BOT)
        girl_close(d, BOT, 820, 1460, 2.0, t, f, look=-1, la=-6, ra=6)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .5), (0, .9), (1, .6), (2, .5), (2, .95), (3, .5), (3, .95), (4, .9), (5, .99)])
