"""Comic-book Shorts engine: halftone panels, caption boxes, starbursts, the narrator and the male lead.
An episode's make.py sets HERE, SCENES, HOOK, PART, END_CARD and defines panels(), scene() and pops(), then calls main(sys.modules[__name__]).
SCENES: one list per scene of (voice tag, caption) segments; the caption words must match voice/words.json one to one.
"""
import sys, os, math, subprocess, json, re
from PIL import Image, ImageDraw, ImageFont, ImageOps

S = 2  # supersample, for smooth lines
W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = ROOT + '/assets/bg/'
SAFE = (204, 1716)  # rows still on screen when a 9:16 video fills a 1:1.4 screen (iPhone Duo); keep words and faces inside
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
COMIC = '/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf'
INK, PAPER, RED = (28, 28, 32), (250, 246, 236), (226, 61, 52)
ORANGE, BLUE, YEL, WHITE = (245, 146, 30), (52, 120, 220), (255, 214, 64), (255, 255, 255)
CAPTION_BG = (255, 236, 120)
SH = [(20, 20, 40)]  # shadow colour

# The face must say what the voice says: every voice tag maps to a face. Unknown tags fall back by keyword.
TAG_FACE = {'playfully annoyed': 'annoyed', 'annoyed': 'annoyed', 'determined': 'annoyed', 'frustrated': 'annoyed',
            'dramatic, amused': 'smug', 'cheerful sarcasm': 'smug', 'sarcastic': 'smug', 'smug': 'smug',
            'gasps, playful': 'o', 'gasps': 'o', 'shocked': 'o',
            'dramatic whisper': 'worried', 'dramatic': 'worried', 'confused': 'worried', 'nervous': 'worried', 'worried': 'worried',
            'creeped out': 'scared', 'scared': 'scared', 'serious, low voice': 'flat', 'serious': 'flat',
            'amused': 'smile', 'warm': 'smile', 'cheerful': 'smile', 'playful': 'big', 'gasps, then laughing': 'big', 'laughing': 'big'}
def tag_face(tag):
    if tag in TAG_FACE: return TAG_FACE[tag]
    for k in ('laugh', 'gasp', 'whisper', 'creep', 'annoy', 'sarcas', 'amused', 'warm', 'serious'):
        if k in tag: return next(v for t_, v in TAG_FACE.items() if k in t_)
    return 'smile'


# ---------- drawing helpers (coordinates in 1080x1920 space) ----------
_fonts = {}
def _f(path, size):
    k = (path, int(round(size * S)))
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, max(1, k[1]))
    return _fonts[k]
def font(size): return _f(FONT, size)
def cfont(size): return _f(COMIC, size)
def P(v): return int(round(v * S))

def line(d, pts, w=12, col=INK):
    pts = [(P(x), P(y)) for x, y in pts]
    d.line(pts, fill=col, width=P(w), joint='curve')
    r = P(w) / 2
    for x, y in (pts[0], pts[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=col)
def circ(d, x, y, r, fill=None, outline=INK, w=12):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=fill, outline=outline, width=P(w))
def rrect(d, x0, y0, x1, y1, r=20, fill=None, outline=INK, w=10):
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(r), fill=fill, outline=outline, width=P(w))
def text(d, x, y, s, size, col=INK, anchor='mm'):
    d.text((P(x), P(y)), s, font=font(size), fill=col, anchor=anchor)
def ctext(d, x, y, s, size, col=INK, anchor='mm', stroke=0, sc=INK):
    d.text((P(x), P(y)), s, font=cfont(size), fill=col, anchor=anchor, stroke_width=P(stroke), stroke_fill=sc)
def tw(s, size): return font(size).getlength(s) / S
def ctw(s, size): return cfont(size).getlength(s) / S
def poly(d, pts, fill, w=8, outline=INK):
    d.polygon([(P(x), P(y)) for x, y in pts], fill=fill, outline=outline, width=P(w) if outline else 0)

def pop(t, t0, dur=0.28):
    """0 before t0, overshoots, settles at 1."""
    if t < t0: return 0
    u = min(1, (t - t0) / dur) - 1
    return 1 + 3.6 * u ** 3 + 2.6 * u ** 2

def wrap(s, size, maxw, measure=None):
    measure = measure or ctw
    out, cur = [], ''
    for w_ in s.split():
        if cur and measure(cur + ' ' + w_, size) > maxw: out.append(cur); cur = w_
        else: cur = (cur + ' ' + w_).strip()
    return out + [cur]


# ---------- comic panels ----------
_cache = {}
def halftone(img, col=(20, 20, 40), step=14):
    g = img.convert('L'); out = img.copy(); d = ImageDraw.Draw(out)
    for y in range(0, img.height, step):
        for x in range((y // step % 2) * step // 2, img.width, step):
            r = (1 - g.getpixel((x, y)) / 255) * step * 0.42
            if r > 0.8: d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    return out

def comic_bg(name):
    """A background from assets/bg, posterised and halftoned like a printed comic."""
    if name not in _cache:
        b = Image.open(BG + name + '.png').convert('RGB').resize((W, H), Image.LANCZOS)
        b = ImageOps.posterize(b, 3)
        _cache[name] = halftone(Image.blend(b, ImageOps.autocontrast(b), 0.5))
    return _cache[name]

MAP = []  # per panel of the current frame: maps a background point to the screen
def paste_panel(im, box, name, focus=(540, 960), tint=None, zoom=1.05):
    x0, y0, x1, y1 = box
    key = (name, box, focus, tint, zoom)
    w, h = x1 - x0, y1 - y0
    sc = max(w / W, h / H) * zoom
    if key not in _cache:
        pan = comic_bg(name).resize((int(W * sc), int(H * sc)), Image.BILINEAR)
        ox = min(max(int(focus[0] * sc - w / 2), 0), pan.width - w); oy = min(max(int(focus[1] * sc - h / 2), 0), pan.height - h)
        pan = pan.crop((ox, oy, ox + w, oy + h))
        if tint: pan = Image.alpha_composite(pan.convert('RGBA'), Image.new('RGBA', pan.size, tint)).convert('RGB')
        _cache[key] = (pan, ox, oy)
    pan, ox, oy = _cache[key]
    im.paste(pan, (x0, y0))
    return lambda x, y: (x0 + x * sc - ox, y0 + y * sc - oy)

def speed_panel(im, box, col=(30, 30, 50), stripe=(45, 45, 70)):
    x0, y0, x1, y1 = box
    pan = Image.new('RGB', (x1 - x0, y1 - y0), col); pd = ImageDraw.Draw(pan)
    for j in range(0, pan.width + pan.height, 40): pd.line([(j, 0), (j - pan.height, pan.height)], fill=stripe, width=10)
    im.paste(pan, (x0, y0))
    return lambda x, y: (x0 + x, y0 + y)

def starburst(d, x, y, k, word, col=YEL):
    if k <= 0.05: return
    pts = []
    for j in range(24):
        r = (150 if j % 2 == 0 else 95) * k
        a = math.radians(j * 15 + 7)
        pts.append((x + r * math.cos(a), y + r * math.sin(a) * 0.75))
    poly(d, pts, col, 7)
    ctext(d, x, y, word, 62 * k, RED, stroke=4, sc=INK)

def caption_box(d, x, y, lines, size=44):
    w = max(ctw(l, size) for l in lines) + 40
    h = len(lines) * size * 1.15 + 26
    rrect(d, x, y, x + w, y + h, r=4, fill=CAPTION_BG, w=6)
    for j, l in enumerate(lines): ctext(d, x + 20, y + 14 + j * size * 1.15, l, size, anchor='la')

def sign(d, x, y, txt, k=1, size=64, col=RED, txt_col=WHITE):
    if k <= 0.05: return
    s = size * k; w = tw(txt, s) / 2 + 36 * k
    rrect(d, x - w, y - s * 0.85, x + w, y + s * 0.85, r=20 * k, fill=col, w=8 * k)
    text(d, x, y, txt, s, txt_col)


# ---------- props ----------
def cam_closeup(d, cx, cy, turn, t, on):
    """3/4 view security camera; turn 0 = looking left, 1 = looking straight at the viewer."""
    dx, dy = 330 - 230 * turn, -90 + 40 * turn
    x0, x1, y0, y1 = cx - 150, cx + 150, cy - 125, cy + 125
    bx0, bx1, by0, by1 = x0 + dx + 40, x1 + dx - 20, y0 + dy + 25, y1 + dy - 25
    pl = (bx1 + 70, by0 - 120)
    rrect(d, pl[0] - 45, pl[1] - 90, pl[0] + 45, pl[1] + 90, r=12, fill=(150, 150, 160), w=8)
    line(d, [((bx0 + bx1) / 2 + 40, by0 + 10), (pl[0], pl[1])], 34, INK)
    line(d, [((bx0 + bx1) / 2 + 40, by0 + 10), (pl[0], pl[1])], 20, (190, 190, 200))
    poly(d, [(x1, y0), (bx1, by0), (bx1, by1), (x1, y1)], (170, 172, 182))
    poly(d, [(x0, y0), (bx0, by0), (bx1, by0), (x1, y0)], (225, 226, 232))
    for j in range(5):
        u = 0.2 + j * 0.14
        line(d, [(x1 + (bx1 - x1) * u, y0 + 60 + (by0 - y0) * u), (x1 + (bx1 - x1) * u, y1 - 60 + (by1 - y1) * u)], 5, (120, 122, 132))
    poly(d, [(x0 - 30, y0 - 10), (bx0 - 10, by0 - 40), (bx1 + 20, by0 - 40), (x1 + 30, y0 - 10)], (245, 245, 250))
    rrect(d, x0, y0, x1, y1, r=36, fill=(248, 248, 252), w=10)
    d.pieslice([P(x0), P(y0), P(x1), P(y1)], 20, 160, fill=(222, 223, 230))
    rrect(d, x0, y0, x1, y1, r=36, fill=None, w=10)
    lx, ly = cx - 10 * (1 - turn), cy + 8
    for j in range(10):
        a = math.radians(j * 36 + 18)
        circ(d, lx + 112 * math.cos(a), ly + 104 * math.sin(a), 9, fill=(200, 40, 50) if on else (120, 20, 30), w=3)
    circ(d, lx, ly, 92, fill=(18, 18, 26), w=8)
    circ(d, lx, ly, 70, fill=(40, 52, 96), w=4)
    circ(d, lx, ly, 46, fill=(70, 92, 170), outline=None, w=0)
    ix = lx + (-26 * (1 - turn) + 6 * math.sin(t * 2.2) * turn)
    circ(d, ix, ly, 24, fill=RED if on else (60, 20, 30), outline=None, w=0)
    if on and int(t * 2.5) % 2 == 0: circ(d, ix, ly, 40, fill=(255, 60, 60, 90), outline=None, w=0)
    d.ellipse([P(lx - 60), P(ly - 62), P(lx - 18), P(ly - 30)], fill=(235, 240, 255))
    circ(d, lx + 40, ly + 44, 8, fill=(200, 210, 240), outline=None, w=0)
    if int(t * 2) % 2 == 0: circ(d, x1 - 36, y0 + 34, 13, fill=RED, w=4)
    if 0.05 < turn < 0.98 or (on and abs(math.sin(t * 2.2)) > 0.9):
        for r in (210, 250, 290):
            d.arc([P(cx - r), P(cy - r * 0.8), P(cx + r), P(cy + r * 0.8)], 150, 210, fill=INK, width=P(8))

def wall_cam(d, x, y, k, t, face=-1):
    """A small security camera on a wall, lens towards face (-1 left, 1 right), red eye blinking."""
    if k <= 0.05: return
    s = 0.6 * k
    ax, bx_ = sorted((x - face * 70 * s, x - face * 40 * s))
    rrect(d, ax, y - 60 * s, bx_, y + 10 * s, r=6, fill=(150, 150, 160), w=5)
    rrect(d, min(x, x - face * 60 * s), y - 26 * s, max(x, x - face * 60 * s), y + 26 * s, r=12, fill=(240, 240, 246), w=6)
    circ(d, x, y, 22 * s, fill=(20, 20, 30), w=5)
    if int(t * 2.5) % 2 == 0: circ(d, x, y, 30 * s, fill=(255, 60, 60, 110), outline=None, w=0)
    circ(d, x, y, 10 * s, fill=RED, outline=None, w=0)

def rec(d, x, y, t_global, start=(2, 14, 7)):
    """Ticking REC readout; counts up in real seconds across scenes."""
    h, m_, s_ = start
    s_ += int(t_global)
    if int(t_global * 2) % 2 == 0: circ(d, x, y, 12, fill=RED, outline=None, w=0)
    ctext(d, x + 24, y, f'REC  {h:02d}:{m_ + s_ // 60:02d}:{s_ % 60:02d}', 34, WHITE, anchor='lm')


# ---------- characters ----------
def _eyes_mouth(d, hx, hy, s, face, look, t, lashes):
    ex = look * 12 * s
    for sx in (-28, 28):
        cx, cy = hx + sx * s + ex, hy + 2 * s
        if t % 2.9 < 0.12:
            line(d, [(cx - 10 * s, cy), (cx + 10 * s, cy)], 6 * s)
            continue
        big = face in ('scared', 'o')
        d.ellipse([P(cx - 8 * s), P(cy - (13 if big else 11) * s), P(cx + 8 * s), P(cy + (13 if big else 11) * s)], fill=INK)
        if lashes:  # three small flicks at the outer corner
            side = 1 if sx > 0 else -1
            for k in range(3):
                a0 = math.radians(-60 + side * (20 + k * 18)) if side > 0 else math.radians(-120 - (20 + k * 18))
                bx, by = cx + 9 * s * math.cos(a0), cy + 12 * s * math.sin(a0)
                line(d, [(bx, by), (bx + 7 * s * math.cos(a0) + side * 2 * s, by + 7 * s * math.sin(a0) - 2 * s)], 3.5 * s)
    tilt = {'annoyed': 1, 'smug': 0.6, 'worried': -1, 'scared': -1.4, 'o': -1.2, 'flat': 0, 'smile': -0.2, 'big': -0.3}.get(face)  # 'flat' = serious, not angry
    if tilt is not None:
        for sx in (-1, 1):
            bx = hx + ex + sx * 28 * s
            line(d, [(bx - sx * 14 * s, hy - 22 * s + tilt * 7 * s), (bx + sx * 14 * s, hy - 22 * s - tilt * 5 * s)], (7 if lashes else 10) * s)
    mx, my = hx + ex, hy + 30 * s
    lip = (210, 70, 90) if lashes else INK
    if face == 'annoyed': d.arc([P(mx - 17 * s), P(my - 2 * s), P(mx + 17 * s), P(my + 24 * s)], 200, 340, fill=lip, width=P(7 * s))
    elif face == 'worried':
        line(d, [(mx - 18 * s, my + 6 * s), (mx - 9 * s, my + 1 * s), (mx, my + 6 * s), (mx + 9 * s, my + 1 * s), (mx + 18 * s, my + 6 * s)], 6 * s, lip)
    elif face == 'smug': line(d, [(mx - 16 * s, my + 6 * s), (mx + 6 * s, my + 6 * s), (mx + 18 * s, my - 2 * s)], 6 * s, lip)
    elif face == 'scared': d.ellipse([P(mx - 11 * s), P(my - 6 * s), P(mx + 11 * s), P(my + 16 * s)], fill=lip, outline=INK, width=P(4 * s))
    elif face == 'o': circ(d, mx, my + 4 * s, 10 * s, fill=lip, outline=INK, w=4 * s)
    elif face == 'smile': d.arc([P(mx - 18 * s), P(my - 16 * s), P(mx + 18 * s), P(my + 12 * s)], 20, 160, fill=lip, width=P(7 * s))
    elif face == 'big': d.pieslice([P(mx - 22 * s), P(my - 20 * s), P(mx + 22 * s), P(my + 18 * s)], 0, 180, fill=lip)
    else: line(d, [(mx - 15 * s, my + 2 * s), (mx + 15 * s, my + 2 * s)], 6 * s, lip)

def _end(p, a, l):
    a = math.radians(a); return (p[0] + l * math.sin(a), p[1] + l * math.cos(a))

HAIR, SKIRT, TOP = (88, 52, 36), (40, 60, 140), BLUE
PJ, PJ_DOT = (184, 168, 226), (250, 246, 255)  # lavender pyjamas with white dots
SKIN = WHITE  # the narrator and Mr. Hale; other cast members bring their own skin tone

def glasses(d, hx, hy, s, look, col=INK):
    ex = look * 12 * s
    for sx in (-28, 28): circ(d, hx + sx * s + ex, hy + 2 * s, 19 * s, fill=None, outline=col, w=5 * s)
    line(d, [(hx - 9 * s + ex, hy), (hx + 9 * s + ex, hy)], 4 * s, col)

def girl(d, x, y, s=1.0, la=-18, ra=18, ll=-6, rl=6, shirt=TOP, lean=0, face='smile', look=0, t=0, pj=False,
         skin=SKIN, hair='long', hair_col=HAIR, clip=(240, 90, 140), bottom='skirt', bottom_col=SKIRT, pearls=True, specs=False):
    """A woman. Defaults are the narrator: long brown hair, bangs, pink clip, three lash flicks, pearl necklace, fitted top, flared navy skirt.
    No bust. pj=True: at home at night, in loose lavender pyjamas (top and long trousers), no necklace.
    Cast options: hair 'long' | 'curly' (big curls) | 'ponytail' | 'bun'; bottom 'skirt' | 'pants'; specs = glasses; clip None = no clip."""
    leg, body, arm, hr, w = 118 * s, 150 * s, 118 * s, 84 * s, 11 * s
    hip = (x + lean * 0.3, y - leg); neck = (hip[0] + lean, hip[1] - body)
    hx, hy = neck[0] + lean * 0.4, neck[1] - hr * 0.8
    sway = math.sin(t * 3) * 6 * s
    d.ellipse([P(x - 70 * s), P(y - 12 * s), P(x + 70 * s), P(y + 14 * s)], fill=SH[0])
    if hair == 'long':
        poly(d, [(hx - hr * 1.02, hy), (hx - hr + sway, hy + hr * 1.6), (hx + hr + sway, hy + hr * 1.6), (hx + hr * 1.02, hy)], hair_col, 8 * s)
    elif hair == 'curly':  # a big round cloud of curls behind the head
        for j in range(14):
            a = math.radians(-200 + j * 17); r = hr * (1.08 + 0.1 * (j % 2))
            circ(d, hx + r * math.cos(a), hy - hr * 0.1 + r * math.sin(a) * 0.95, hr * 0.42, fill=hair_col, w=6 * s)
    elif hair == 'ponytail':  # swinging tail with a band, behind the head
        tx = hx - hr * 0.95; ty = hy - hr * 0.35; sw2 = math.sin(t * 4) * 8 * s
        d.ellipse([P(tx - hr * 0.55 + sw2), P(ty), P(tx + hr * 0.15 + sw2), P(ty + hr * 1.3)], fill=hair_col, outline=INK, width=P(7 * s))
        circ(d, tx + 4 * s, ty + 6 * s, 11 * s, fill=(240, 90, 140) if clip else (230, 70, 60), w=5 * s)
    elif hair == 'bun':
        circ(d, hx, hy - hr * 1.12, hr * 0.42, fill=hair_col, w=7 * s)
    for sx, ang in ((-16, ll), (16, rl)):
        p0 = (hip[0] + sx * s, hip[1]); p1 = _end(p0, ang, leg)
        if pj or bottom == 'pants':  # trousers to the ankle
            line(d, [p0, p1], 30 * s, INK); line(d, [p0, p1], 18 * s, PJ if pj else bottom_col)
            line(d, [p1, (p1[0] + (14 if sx > 0 else -14) * s, p1[1])], w)
        else:
            line(d, [p0, p1, (p1[0] + (16 if sx > 0 else -16) * s, p1[1])], w)
    waist = (neck[0] + (hip[0] - neck[0]) * 0.55, neck[1] + body * 0.55)
    if pj:
        top = [(neck[0] - 38 * s, neck[1] + 6 * s), (neck[0] + 38 * s, neck[1] + 6 * s), (hip[0] + 34 * s, hip[1] + 8 * s), (hip[0] - 34 * s, hip[1] + 8 * s)]
        poly(d, top, PJ, outline=None)
        for j in range(9):  # polka dots
            u, v = (j % 3 - 1) * 0.55, 0.2 + (j // 3) * 0.3
            circ(d, neck[0] + u * 34 * s + (j // 3 % 2) * 8 * s, neck[1] + v * body, 4 * s, fill=PJ_DOT, outline=None, w=0)
        line(d, top + [top[0]], w)
        line(d, [(neck[0] - 16 * s, neck[1] + 6 * s), (neck[0], neck[1] + 26 * s), (neck[0] + 16 * s, neck[1] + 6 * s)], 6 * s)  # collar
        line(d, [(neck[0], neck[1] + 26 * s), (hip[0], hip[1])], 4 * s)  # button line
    elif bottom == 'pants':  # a longer fitted top over trousers
        top = [(neck[0] - 36 * s, neck[1] + 6 * s), (neck[0] + 36 * s, neck[1] + 6 * s), (waist[0] + 24 * s, waist[1]), (hip[0] + 32 * s, hip[1] + 8 * s), (hip[0] - 32 * s, hip[1] + 8 * s), (waist[0] - 24 * s, waist[1])]
        poly(d, top, shirt, outline=None); line(d, top + [top[0]], w)
    else:
        torso = [(neck[0] - 36 * s, neck[1] + 6 * s), (neck[0] + 36 * s, neck[1] + 6 * s), (waist[0] + 22 * s, waist[1]), (waist[0] - 22 * s, waist[1])]
        skirt = [(waist[0] - 22 * s, waist[1]), (waist[0] + 22 * s, waist[1]), (hip[0] + 78 * s, hip[1] + 34 * s), (hip[0] - 78 * s, hip[1] + 34 * s)]
        poly(d, torso, shirt, outline=None); line(d, torso + [torso[0]], w)
        poly(d, skirt, bottom_col, outline=None); line(d, skirt + [skirt[0]], w)
    for j in range(7 if pearls and not pj else 0):  # pearl necklace, over the top
        u = (j - 3) / 3
        px, py = neck[0] + u * 30 * s, neck[1] + 12 * s + (1 - u * u) * 16 * s
        circ(d, px, py, 7.5 * s, fill=(252, 250, 240), w=3 * s)
        circ(d, px - 2.5 * s, py - 2.5 * s, 2.2 * s, fill=WHITE, outline=None, w=0)
    hands = []
    for sx, ang in ((-34, la), (34, ra)):
        p0 = (neck[0] + sx * s, neck[1] + 22 * s); p1 = _end(p0, ang, arm)
        line(d, [p0, p1], w * 0.9); circ(d, p1[0], p1[1], 12 * s, fill=skin, w=7 * s); hands.append(p1)
    circ(d, hx, hy, hr, fill=skin, w=w)
    if hair == 'curly':  # curls along the hairline
        for j in range(6): circ(d, hx - hr * 0.75 + j * hr * 0.3, hy - hr * 0.86 + (j % 2) * 6 * s, hr * 0.26, fill=hair_col, w=5 * s)
    elif hair == 'bun':
        d.chord([P(hx - hr), P(hy - hr), P(hx + hr), P(hy + hr)], 192, 348, fill=hair_col, outline=INK, width=P(8 * s))
    elif hair == 'ponytail':  # pulled back, side-swept fringe
        d.chord([P(hx - hr), P(hy - hr), P(hx + hr), P(hy + hr)], 188, 352, fill=hair_col, outline=INK, width=P(8 * s))
        poly(d, [(hx - hr * 0.2, hy - hr * 0.98), (hx + hr * 0.9, hy - hr * 0.55), (hx + hr * 0.2, hy - hr * 0.5)], hair_col, 6 * s)
    else:
        d.chord([P(hx - hr), P(hy - hr * 1.02), P(hx + hr), P(hy + hr * 0.45)], 180, 360, fill=hair_col, outline=INK, width=P(8 * s))
    if clip and hair in ('long', 'curly'): circ(d, hx + hr * 0.78, hy - hr * 0.62, 15 * s, fill=clip, w=6 * s)
    _eyes_mouth(d, hx, hy, s, face, look, t, lashes=True)
    if specs: glasses(d, hx, hy, s, look)
    return dict(lh=hands[0], rh=hands[1], head=(hx, hy), top=hy - hr)

MHAIR, MSHIRT, PANTS, SHOE = (70, 50, 38), (140, 150, 166), (54, 58, 70), (40, 36, 34)
def guy(d, x, y, s=1.0, la=-18, ra=18, ll=-6, rl=6, shirt=MSHIRT, lean=0, face='smile', look=0, t=0,
        skin=SKIN, hair='swept', hair_col=MHAIR, top='shirt', pants=PANTS, specs=False, mustache=False, freckles=False):
    """A man. Defaults are Mr. Hale: side-swept hair with a little quiff, ears, soft level brows, collared button shirt, trousers, shoes.
    Friendly by default; his face follows the voice tag like hers.
    Cast options: hair 'swept' | 'buzz' | 'curly' | 'bald' (grey sides); top 'shirt' | 'tee' | 'hoodie' | 'sweater';
    specs = glasses; mustache; freckles."""
    leg, body, arm, hr, w = 124 * s, 156 * s, 124 * s, 84 * s, 11 * s
    hip = (x + lean * 0.3, y - leg); neck = (hip[0] + lean, hip[1] - body)
    hx, hy = neck[0] + lean * 0.4, neck[1] - hr * 0.8
    d.ellipse([P(x - 74 * s), P(y - 12 * s), P(x + 74 * s), P(y + 14 * s)], fill=SH[0])
    for sx, ang in ((-18, ll), (18, rl)):  # trousers and shoes
        p0 = (hip[0] + sx * s, hip[1]); p1 = _end(p0, ang, leg - 8 * s)
        line(d, [p0, p1], 30 * s, INK); line(d, [p0, p1], 18 * s, pants)
        fx = p1[0] + (12 if sx > 0 else -12) * s
        d.ellipse([P(fx - 20 * s), P(p1[1] - 4 * s), P(fx + 20 * s), P(p1[1] + 14 * s)], fill=SHOE, outline=INK, width=P(5 * s))
    if top == 'hoodie':  # the hood, bunched behind the neck
        d.ellipse([P(neck[0] - 50 * s), P(neck[1] - 20 * s), P(neck[0] + 50 * s), P(neck[1] + 26 * s)], fill=shirt, outline=INK, width=P(7 * s))
    torso = [(neck[0] - 42 * s, neck[1] + 6 * s), (neck[0] + 42 * s, neck[1] + 6 * s), (hip[0] + 32 * s, hip[1] + 6 * s), (hip[0] - 32 * s, hip[1] + 6 * s)]
    poly(d, torso, shirt, outline=None); line(d, torso + [torso[0]], w)
    if top == 'shirt':
        for sx in (-1, 1):  # collar points
            poly(d, [(neck[0], neck[1] + 8 * s), (neck[0] + sx * 22 * s, neck[1] + 2 * s), (neck[0] + sx * 14 * s, neck[1] + 26 * s)], WHITE, 5 * s)
        line(d, [(neck[0], neck[1] + 20 * s), (hip[0], hip[1] + 4 * s)], 4 * s)  # placket
        for j in range(3): circ(d, neck[0] + (hip[0] - neck[0]) * (0.3 + j * 0.25), neck[1] + body * (0.3 + j * 0.25), 3.5 * s, fill=INK, outline=None, w=0)
    elif top == 'hoodie':
        for sx in (-1, 1): line(d, [(neck[0] + sx * 10 * s, neck[1] + 14 * s), (neck[0] + sx * 12 * s, neck[1] + 60 * s)], 4 * s, WHITE)  # drawstrings
        rrect(d, hip[0] - 26 * s, hip[1] - 52 * s, hip[0] + 26 * s, hip[1] - 14 * s, r=8 * s, fill=None, w=5 * s)  # front pocket
    elif top == 'sweater':
        d.arc([P(neck[0] - 22 * s), P(neck[1] - 6 * s), P(neck[0] + 22 * s), P(neck[1] + 22 * s)], 0, 180, fill=INK, width=P(5 * s))
        line(d, [(hip[0] - 32 * s, hip[1] - 6 * s), (hip[0] + 32 * s, hip[1] - 6 * s)], 5 * s)  # ribbed hem
    else:  # tee
        d.arc([P(neck[0] - 18 * s), P(neck[1] - 4 * s), P(neck[0] + 18 * s), P(neck[1] + 18 * s)], 0, 180, fill=INK, width=P(5 * s))
    hands = []
    for sx, ang in ((-40, la), (40, ra)):
        p0 = (neck[0] + sx * s, neck[1] + 20 * s); p1 = _end(p0, ang, arm)
        line(d, [p0, p1], w); circ(d, p1[0], p1[1], 13 * s, fill=skin, w=7 * s); hands.append(p1)
    for sx in (-1, 1): circ(d, hx + sx * hr * 0.98, hy + hr * 0.08, hr * 0.2, fill=skin, w=7 * s)  # ears
    if hair == 'curly':  # curls behind the top of the head
        for j in range(9):
            a = math.radians(-180 + j * 22.5); circ(d, hx + hr * 0.92 * math.cos(a), hy + hr * 0.9 * math.sin(a) - 4 * s, hr * 0.32, fill=hair_col, w=6 * s)
    circ(d, hx, hy, hr, fill=skin, w=w)
    def hp(u, v): return (hx + u * hr, hy + v * hr)
    if hair == 'swept':
        hairpts = [hp(-1.0, -0.15), hp(-0.98, -0.55), hp(-0.7, -0.92), hp(-0.2, -1.12), hp(0.25, -1.22), hp(0.6, -1.08),  # quiff on top
                   hp(0.92, -0.72), hp(1.0, -0.2), hp(0.86, -0.42), hp(0.5, -0.62), hp(0.05, -0.52), hp(-0.45, -0.58), hp(-0.82, -0.36)]  # swept fringe
        poly(d, hairpts, hair_col, 7 * s)
        line(d, [hp(-0.05, -0.62), hp(0.35, -1.0)], 4 * s, (110, 82, 62))  # shine on the side part
    elif hair == 'buzz':
        d.chord([P(hx - hr), P(hy - hr), P(hx + hr), P(hy + hr)], 200, 340, fill=hair_col, outline=INK, width=P(6 * s))
    elif hair == 'curly':
        for j in range(5): circ(d, hx - hr * 0.6 + j * hr * 0.3, hy - hr * 0.84 + (j % 2) * 5 * s, hr * 0.24, fill=hair_col, w=5 * s)
    elif hair == 'bald':  # grey tufts above the ears
        for sx in (-1, 1): d.chord([P(hx + sx * hr * 0.9 - hr * 0.28), P(hy - hr * 0.5), P(hx + sx * hr * 0.9 + hr * 0.28), P(hy + hr * 0.1)], 0, 360, fill=hair_col, outline=INK, width=P(5 * s))
        d.arc([P(hx - hr * 0.5), P(hy - hr * 0.92), P(hx - hr * 0.1), P(hy - hr * 0.6)], 200, 280, fill=WHITE, width=P(5 * s))  # shine
    _eyes_mouth(d, hx, hy, s, face, look, t, lashes=False)
    ex = look * 12 * s
    if freckles:
        for sx in (-1, 1):
            for k in range(3): circ(d, hx + ex + sx * (30 + k * 8) * s, hy + (18 + (k % 2) * 6) * s, 2.6 * s, fill=(200, 120, 80), outline=None, w=0)
    if mustache:
        for sx in (-1, 1): d.ellipse([P(hx + ex + sx * 2 * s - (20 if sx < 0 else 0) * s), P(hy + 16 * s), P(hx + ex + sx * 2 * s + (20 if sx > 0 else 0) * s), P(hy + 27 * s)], fill=hair_col, outline=INK, width=P(3 * s))
    if specs: glasses(d, hx, hy, s, look)
    return dict(lh=hands[0], rh=hands[1], head=(hx, hy), top=hy - hr * 1.22)


# The cast: mix and match per story. Each entry: drawing function, its options, voice ("f"/"m"), one-line look.
CAST = {
    'mia':   (girl, dict(), 'f', 'the narrator: long brown hair, pink clip, pearls, blue top, navy skirt'),
    'zoe':   (girl, dict(skin=(150, 98, 66), hair='curly', hair_col=(34, 26, 24), clip=(250, 200, 40), shirt=(245, 146, 30), bottom='pants', bottom_col=(60, 90, 150), pearls=False),
              'f', 'big black curls, yellow clip, orange top, jeans'),
    'priya': (girl, dict(skin=(214, 160, 120), hair='ponytail', hair_col=(30, 24, 30), shirt=(30, 150, 140), bottom_col=(190, 40, 60), pearls=False, specs=True, clip=None),
              'f', 'black ponytail, glasses, teal top, red skirt'),
    'rose':  (girl, dict(hair='bun', hair_col=(200, 200, 205), shirt=(150, 100, 170), bottom_col=(90, 70, 110), pearls=True, specs=True, clip=None),
              'f', 'grandma: grey bun, glasses, pearls, purple cardigan'),
    'hale':  (guy, dict(), 'm', 'Mr. Hale: side-swept brown hair, grey collared shirt'),
    'marcus': (guy, dict(skin=(120, 78, 52), hair='buzz', hair_col=(30, 24, 22), shirt=(214, 50, 50), top='hoodie', pants=(40, 44, 56)),
               'm', 'buzz cut, red hoodie, dark jeans'),
    'dave':  (guy, dict(hair='curly', hair_col=(196, 96, 40), shirt=(70, 160, 80), top='tee', pants=(70, 90, 140), freckles=True),
              'm', 'curly ginger hair, freckles, green tee'),
    'walt':  (guy, dict(skin=(232, 196, 166), hair='bald', hair_col=(205, 205, 210), shirt=(140, 96, 60), top='sweater', pants=(110, 100, 90), specs=True, mustache=True),
              'm', 'grandpa: bald with grey sides, glasses, mustache, brown sweater'),
}
def cast(d, name, x, y, **kw):
    """Draw a cast member by name; any option (pose, face, look, t, pj...) passes through."""
    fn, opts, _, _ = CAST[name]
    return fn(d, x, y, **{**opts, **kw})


# ---------- timing ----------
def synth(ep):
    """Timing from the recorded narration: one [start_ms, end_ms] per caption word, cuts placed in the pauses."""
    words = json.load(open(ep.HERE + '/voice/words.json'))
    n = sum(len(c.split()) for segs in ep.SCENES for _, c in segs)
    assert len(words) == n, f'words.json has {len(words)} words, script {n}'
    err = subprocess.run(['ffmpeg', '-i', ep.VOICE, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    sil = list(zip(*[[float(v) for v in re.findall(rf'silence_{k}: ([0-9.]+)', err)] for k in ('start', 'end')]))
    L = ep.LEAD_IN
    w, scenes = iter(words), []
    for segs in ep.SCENES:
        scenes.append([dict(tag=tag, cap=cap, face=tag_face(tag), words=[tuple(v / 1000 + L for v in next(w)[-2:]) for _ in cap.split()])
                       for tag, cap in segs])
    cuts = [0.0]
    for prev, nxt in zip(scenes, scenes[1:]):
        a, b = prev[-1]['words'][-1][1] - L, nxt[0]['words'][0][0] - L
        cand = [(e - st, st, e) for st, e in sil if e > a - 0.3 and st < b + 0.1]
        if cand:
            _, st, e = max(cand); c = max(a, e - min(0.22, (e - st) / 2))
            first = nxt[0]['words'][0]; nxt[0]['words'][0] = (min(first[0], e + L), first[1])
        else:
            c = (a + b) / 2
        cuts.append(round((c + L) * FPS) / FPS)
    cuts.append(math.ceil((scenes[-1][-1]['words'][-1][1] + ep.TAIL) * FPS) / FPS)
    timing = []
    for row, c0, c1 in zip(scenes, cuts, cuts[1:]):
        for sg in row:
            sg['words'] = [(a - c0, b - c0) for a, b in sg['words']]
            sg['t0'], sg['t1'], sg['last'] = sg['words'][0][0], sg['words'][-1][1], sg['words'][-1][0]
        timing.append(dict(segs=row, frames=round((c1 - c0) * FPS), dur=c1 - c0, start=c0))
    return timing

def seg_at(T, t):
    """The segment being spoken (or last spoken) at time t of the scene."""
    cur = T['segs'][0]
    for sg in T['segs']:
        if t >= sg['t0'] - 0.15: cur = sg
    return cur
def face(T, t): return seg_at(T, t)['face']


# ---------- frame ----------
def frame(ep, i, t, T):
    im = Image.new('RGB', (W, H), PAPER)
    MAP.clear()
    specs = ep.panels(i, t, T)
    for spec in specs:
        box, name = spec[0], spec[1]
        MAP.append(speed_panel(im, box, *spec[2:]) if name == 'speed' else paste_panel(im, box, name, *spec[2:]))
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ep.scene(d, i, t, T)
    for spec in specs:
        x0, y0, x1, y1 = spec[0]; d.rectangle([P(x0), P(y0), P(x1), P(y1)], outline=INK, width=P(10))
    im = im.convert('RGBA'); im.alpha_composite(ov.reduce(S))
    z = 1 + 0.03 * t / T['dur'] + 0.05 * max(0, 1 - t / 0.2) ** 2  # slow push-in, small punch on each cut
    w, h = W / z, H / z
    im = im.resize((W, H), Image.BILINEAR, box=(W / 2 - w / 2, H * 0.47 - h * 0.47, W / 2 + w / 2, H * 0.47 + h * 0.53))
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sg = seg_at(T, t)
    cy = getattr(ep, 'CAPTION_Y', {}).get(i, 232)
    ending = i == len(ep.SCENES) - 1 and ep.END_CARD and t > T['segs'][-1]['t1'] + getattr(ep, 'END_DELAY', 0.35)  # the end card stands alone
    if (t >= T['segs'][0]['t0'] - 0.15 or i > 0) and not ending:
        caption_box(d, 52, cy, wrap(sg["cap"].upper(), 44, 700))
    tag = ep.TAGS[i] if hasattr(ep, 'TAGS') else f'PART {ep.PART}'  # one-off stories show a per-scene badge (DAY 1...)
    rrect(d, W - 60 - ctw(tag, 36) - 36, cy, W - 60, cy + 62, r=8, fill=RED, w=6)
    ctext(d, W - 60 - (ctw(tag, 36) + 36) / 2, cy + 31, tag, 36, WHITE)
    last = len(ep.SCENES) - 1
    if i == last and ep.END_CARD:
        ty = getattr(ep, 'END_Y', 960)
        sign(d, 540, ty, ep.END_CARD, pop(t, T['segs'][-1]['t1'] + getattr(ep, 'END_DELAY', 0.35)),  getattr(ep, 'END_SIZE', 66))
    if i == 0 and t < 1.8 and ep.HOOK:
        k = pop(t, -0.25, 0.25) * min(1, (1.8 - t) / 0.25) * (1 + 0.03 * math.sin(t * 18))
        if k > 0.05:
            size = 84 * k * min(1, 940 / max(tw(l, 84) + 80 for l in ep.HOOK))
            w = max(tw(l, size) for l in ep.HOOK) / 2 + 40 * k
            h = len(ep.HOOK) * size * 0.62 + 30 * k
            hy = getattr(ep, 'HOOK_Y', 780)  # an episode can lift the hook off a face it would cover
            rrect(d, 540 - w, hy - h, 540 + w, hy + h, r=36 * k, fill=RED, w=10 * k)
            for j, l in enumerate(ep.HOOK): text(d, 540, hy + (j - (len(ep.HOOK) - 1) / 2) * size * 1.15, l, size, WHITE)
    im.alpha_composite(ov.reduce(S))
    return im.convert('RGB')


# ---------- output ----------
def preview(ep, timing, picks):
    os.makedirs(ep.HERE + '/out', exist_ok=True)
    ims = []
    for i, u in picks:
        im = frame(ep, i, timing[i]['dur'] * u, timing[i]); dd = ImageDraw.Draw(im)
        for y in SAFE: dd.line([(0, y), (W, y)], fill=(0, 140, 255), width=6)  # what an iPhone Duo shows
        ims.append(im.reduce(3))
    sheet = Image.new('RGB', (360 * len(ims), 640))
    for k, im in enumerate(ims): sheet.paste(im, (360 * k, 0))
    sheet.save(ep.HERE + '/out/preview.png')

SFX = {'splash': "anoisesrc=d=0.6:c=pink:a=0.5,lowpass=f=1500,afade=t=out:st=0:d=0.6",
       'whirr': "aevalsrc='0.22*sin(2*PI*(110+50*sin(2*PI*7*t))*t)':d=1.2:s=44100,afade=t=out:st=0.8:d=0.4",
       'beep': "aevalsrc='0.2*sin(2*PI*1320*t)*lt(mod(t\\,0.2)\\,0.12)':d=0.42:s=44100",
       'whoosh': "anoisesrc=d=0.5:c=white:a=0.3,bandpass=f=900:w=600,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.3",
       'step': "aevalsrc='0.6*sin(2*PI*62*t)*exp(-22*t)':d=0.3:s=44100",
       'creak': "aevalsrc='0.12*sin(2*PI*(260+90*sin(2*PI*11*t))*t)':d=0.7:s=44100,afade=t=out:st=0.35:d=0.35"}
def sfx_file(out, kind):
    f = f'{out}/sfx_{kind}.wav'
    if not os.path.exists(f): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', SFX[kind], '-ac', '2', '-ar', '44100', f], check=True)
    return f

def render(ep, timing):
    OUT = ep.HERE + '/out'; os.makedirs(OUT, exist_ok=True)
    parts = []
    for i, T in enumerate(timing):
        tmp, dst = f'{OUT}/s{i}.tmp.mp4', f'{OUT}/s{i}.mp4'
        if os.path.exists(dst) and '--force' not in sys.argv: parts.append(dst); continue
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for n in range(T['frames']): p.stdin.write(frame(ep, i, n / FPS, T).tobytes())
        p.stdin.close()
        assert p.wait() == 0
        os.replace(tmp, dst); parts.append(dst); print('scene', i, T['frames'], 'frames', flush=True)
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video.mp4'], check=True)
    pw = f'{OUT}/pop.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
                    "aevalsrc='0.3*sin(2*PI*(420+2600*t)*t)*exp(-30*t)':d=0.16:s=44100", '-ac', '2', pw], check=True)
    ins, n = ['-i', ep.VOICE], 1
    filt = [f"[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=3dB,adelay={int(ep.LEAD_IN * 1000)}:all=1[a0]"]
    for i, T in enumerate(timing):
        for tp in ep.pops(i, T):
            ins += ['-i', pw]
            filt.append(f"[{n + 1}:a]adelay={int((T['start'] + tp) * 1000)}:all=1[a{n}]"); n += 1
        for tp, kind in getattr(ep, 'sfx', lambda i, T: [])(i, T):  # optional sound effects: (time in scene, kind)
            ins += ['-i', sfx_file(OUT, kind)]
            filt.append(f"[{n + 1}:a]adelay={int((T['start'] + tp) * 1000)}:all=1[a{n}]"); n += 1
    off = timing[-1]['start'] + timing[-1]['dur']
    fc = ';'.join(filt) + ';' + ''.join(f'[a{k}]' for k in range(n)) + f'amix=inputs={n}:normalize=0,apad=whole_dur={off}[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/video.mp4', *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', str(off), '-movflags', '+faststart', f'{ep.HERE}/short.mp4'], check=True)
    print('total', round(off, 2), 's')

def main(ep, picks=None):
    timing = synth(ep)
    assert all(T['segs'][-1]['t1'] <= T['dur'] for T in timing)
    total = sum(T['dur'] for T in timing)
    assert total < getattr(ep, 'MAX_SECONDS', 60), total  # Shorts default; long one-offs raise it
    print('scene seconds:', [round(T['dur'], 2) for T in timing], 'total', round(total, 2))
    if sys.argv[1] == 'preview':
        preview(ep, timing, picks or [(i, u) for i in range(len(timing)) for u in (0.3, 0.9)])
    else:
        render(ep, timing)
