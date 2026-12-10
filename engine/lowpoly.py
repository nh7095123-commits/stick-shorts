"""Low-poly PS1-style story engine (the channel's style from Dec 10).
Flat-shaded triangles drawn at 270x480 with screen-space vertex snapping (the wobble) and an ordered dither,
scaled 4x nearest-neighbour; one big caption word at a time on top at full resolution.
An episode module defines VOICE, WORDS (path), KEY (yellow words), END_CARD, TAIL, SHOTS = [(start_s, fn)],
and each fn(t, u) -> (tris, eye, at, sky) where t is the episode time and u the time inside the shot.
Optional: overlay(img, t) for things like a REC stamp. Render with lowpoly.main(module)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH, SCALE, FPS = 270, 480, 4, 30
W, H = LW * SCALE, LH * SCALE
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
font = lambda s: ImageFont.truetype(FONT, s)
YEL, WHITE, BLACK = (255, 214, 40), (255, 255, 255), (0, 0, 0)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5)
SKY_DAY, SKY_DUSK, SKY_NIGHT = ((150, 190, 240), (210, 230, 250)), ((120, 100, 180), (250, 170, 130)), ((10, 14, 36), (34, 40, 80))

# ---------- matrices ----------
def T(x, y, z): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y, z): return np.diag([x, y, z, 1.0])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def pos(M): return M[:3, 3].copy()

# ---------- meshes: a tri is (3x3 world verts, colour, emissive) ----------
BOX = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * 0.5
BOX_F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 6, 2), (3, 7, 6), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]

def xf(M, v): return (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]

def box(tris, M, col, em=False):
    v = xf(M, BOX)
    for f in BOX_F: tris.append((v[list(f)], col, em))

def cyl(tris, M, col, n=8, em=False):
    a = [2 * math.pi * k / n for k in range(n)]
    bot = np.array([[0.5 * math.cos(q), -0.5, 0.5 * math.sin(q)] for q in a]); top = bot + [0, 1, 0]
    bot, top = xf(M, bot), xf(M, top); cb, ct = xf(M, np.array([[0, -0.5, 0]]))[0], xf(M, np.array([[0, 0.5, 0]]))[0]
    for k in range(n):
        j = (k + 1) % n
        tris += [(np.array([bot[k], top[k], top[j]]), col, em), (np.array([bot[k], top[j], bot[j]]), col, em),
                 (np.array([ct, top[j], top[k]]), col, em), (np.array([cb, bot[k], bot[j]]), col, em)]

def cone(tris, M, col, n=7):
    a = [2 * math.pi * k / n for k in range(n)]
    base = xf(M, np.array([[0.5 * math.cos(q), 0, 0.5 * math.sin(q)] for q in a])); tip = xf(M, np.array([[0, 1, 0]]))[0]
    for k in range(n): tris.append((np.array([base[k], tip, base[(k + 1) % n]]), col, False))

def ball(tris, M, col, em=False):
    v = [np.array(p, float) for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for a, b, c in [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (0, 4, 3), (4, 1, 3), (1, 5, 3), (5, 0, 3)]:
        A, B, C = v[a], v[b], v[c]
        ab, bc, ca = [(p + q) / np.linalg.norm(p + q) for p, q in ((A, B), (B, C), (C, A))]
        for tri in ((A, ab, ca), (ab, B, bc), (ca, bc, C), (ab, bc, ca)): tris.append((xf(M, np.array(tri) * 0.5), col, em))

def ground(tris, col=(96, 170, 70), col2=(84, 150, 62), r=7):
    for z in range(-r, r):
        for x in range(-r, r):
            c = col if (x + z) % 2 else col2
            tris.append((np.array([[x, 0, z], [x + 1, 0, z + 1], [x + 1, 0, z]], float), c, False))
            tris.append((np.array([[x, 0, z], [x, 0, z + 1], [x + 1, 0, z + 1]], float), c, False))

# ---------- the cast, in 3D (same looks as the comic cast) ----------
PEACH = (246, 214, 188)
CAST = {
    'mia':    dict(skin=PEACH, hair='long', hair_col=(88, 52, 36), top=(70, 120, 220), bottom='skirt', bottom_col=(40, 60, 140), clip=(240, 90, 140)),
    'zoe':    dict(skin=(150, 98, 66), hair='curly', hair_col=(34, 26, 24), top=(245, 146, 30), bottom='pants', bottom_col=(60, 90, 150), clip=(250, 200, 40)),
    'priya':  dict(skin=(214, 160, 120), hair='ponytail', hair_col=(30, 24, 30), top=(30, 150, 140), bottom='skirt', bottom_col=(190, 40, 60), specs=True),
    'rose':   dict(skin=PEACH, hair='bun', hair_col=(200, 200, 205), top=(150, 100, 170), bottom='skirt', bottom_col=(90, 70, 110), specs=True),
    'hale':   dict(skin=PEACH, hair='swept', hair_col=(70, 50, 38), top=(140, 150, 166), bottom='pants', bottom_col=(54, 58, 70)),
    'marcus': dict(skin=(120, 78, 52), hair='buzz', hair_col=(30, 24, 22), top=(214, 50, 50), bottom='pants', bottom_col=(40, 44, 56)),
    'dave':   dict(skin=PEACH, hair='curly', hair_col=(196, 96, 40), top=(70, 160, 80), bottom='pants', bottom_col=(70, 90, 140)),
    'walt':   dict(skin=(232, 196, 166), hair='bald', hair_col=(205, 205, 210), top=(140, 96, 60), bottom='pants', bottom_col=(110, 100, 90), specs=True, mustache=True),
}
MAINS = ('mia', 'hale')  # the recurring leads; everyone else is a one-off extra

def extra(seed, sex=None):
    """A random one-off side character (same seed -> same look). Registers it in CAST and returns its key."""
    import random
    r = random.Random(seed)
    sex = sex or r.choice('fm')
    key = f'extra{seed}'
    skins = [PEACH, (232, 190, 160), (214, 160, 120), (176, 120, 84), (150, 98, 66), (110, 72, 48)]
    hairs = [(30, 24, 22), (70, 46, 30), (120, 80, 44), (196, 96, 40), (220, 190, 120), (200, 200, 205)]
    tops = [(214, 50, 50), (60, 130, 220), (70, 160, 80), (245, 146, 30), (150, 100, 170), (40, 40, 48), (240, 240, 236), (230, 200, 60)]
    CAST[key] = dict(skin=r.choice(skins), hair=r.choice(['long', 'curly', 'ponytail', 'bun'] if sex == 'f' else ['swept', 'buzz', 'curly', 'bald']),
                     hair_col=r.choice(hairs), top=r.choice(tops), bottom=r.choice(['skirt', 'pants']) if sex == 'f' else 'pants',
                     bottom_col=r.choice([(40, 60, 140), (54, 58, 70), (110, 100, 90), (90, 70, 110), (60, 90, 150)]),
                     specs=r.random() < 0.25, mustache=sex == 'm' and r.random() < 0.2)
    return key

POSE0 = dict(aL=0.12, aR=0.12, fL=0.0, fR=0.0, bend=0.0, head=0.0, turn=0.0, sit=0.0)
POSES = {
    'stand': {}, 'wave': dict(aR=2.6, head=-0.1), 'shrug': dict(aL=0.7, aR=0.7, fL=0.9, fR=0.9, head=0.1),
    'hips': dict(aL=0.9, aR=0.9, fL=-0.3, fR=-0.3), 'hold': dict(aR=0.3, fR=1.4, head=0.15), 'hold2': dict(aL=0.3, aR=0.3, fL=1.3, fR=1.3, head=0.2),
    'point': dict(aR=0.3, fR=1.55), 'look_down': dict(head=0.45, bend=0.1), 'look_up': dict(head=-0.55, bend=-0.08),
    'gasp': dict(aL=0.4, aR=0.4, fL=1.9, fR=1.9, head=-0.1), 'sit': dict(sit=1.0, fL=0.6, fR=0.6, head=0.2),
    'reach': dict(aR=0.2, fR=1.0, bend=0.5, head=0.3), 'think': dict(aR=0.4, fR=2.2, head=0.2, turn=0.3),
}

def pose(name, **kw):
    p = dict(POSE0); p.update(POSES[name]); p.update(kw); return p

def mix(p, q, u):
    u = u * u * (3 - 2 * u) if 0 < u < 1 else min(1, max(0, u))
    return {k: p[k] + (q[k] - p[k]) * u for k in p}

def person(tris, M, who, p, face='smile', t=0.0, blink=True):
    """A cast member, feet at the origin of M, facing +z. Returns (left hand, right hand) matrices."""
    c = CAST[who]
    skin, top, hc = c['skin'], c['top'], c['hair_col']
    sit = p['sit']
    base = M @ T(0, -0.42 * sit, 0)
    for side in (-1, 1):  # legs: hip pivot at y 0.82
        hip = base @ T(side * 0.11, 0.82, 0) @ Rx(-1.5 * sit)
        legcol = skin if c['bottom'] == 'skirt' else c['bottom_col']
        box(tris, hip @ T(0, -0.4, 0) @ S(0.15, 0.8, 0.16), legcol)
        box(tris, hip @ T(0, -0.79, 0.05) @ S(0.17, 0.08, 0.27), (40, 36, 34))  # shoes
    torso = base @ T(0, 0.82, 0) @ Rx(p['bend'])
    if c['bottom'] == 'skirt': box(tris, torso @ T(0, -0.1, 0) @ S(0.46, 0.3, 0.32), c['bottom_col'])
    else: box(tris, torso @ T(0, -0.04, 0) @ S(0.38, 0.16, 0.24), c['bottom_col'])
    box(tris, torso @ T(0, 0.27, 0) @ S(0.4, 0.5, 0.24), top)
    hands = []
    for side, a, f in ((-1, p['aL'], p['fL']), (1, p['aR'], p['fR'])):
        sh = torso @ T(side * 0.25, 0.48, 0) @ Rz(side * a) @ Rx(-f)
        box(tris, sh @ T(0, -0.15, 0) @ S(0.12, 0.3, 0.13), top)
        box(tris, sh @ T(0, -0.42, 0) @ S(0.1, 0.26, 0.11), skin)
        hands.append(sh @ T(0, -0.58, 0))
    box(tris, torso @ T(0, 0.56, 0) @ S(0.12, 0.08, 0.12), skin)  # neck
    hd = torso @ T(0, 0.78, 0) @ Ry(p['turn']) @ Rx(p['head'] + 0.03 * math.sin(t * 2.1))
    box(tris, hd @ S(0.34, 0.38, 0.32), skin)
    hair(tris, hd, c['hair'], hc, c.get('clip'))
    eyes(tris, hd, face, hc, t, blink)
    if c.get('specs'):
        for sx in (-0.075, 0.075): box(tris, hd @ T(sx, 0.03, 0.165) @ S(0.1, 0.075, 0.01), (30, 30, 34))
        for sx in (-0.075, 0.075): box(tris, hd @ T(sx, 0.03, 0.168) @ S(0.075, 0.05, 0.01), (200, 220, 235))
    if c.get('mustache'): box(tris, hd @ T(0, -0.07, 0.17) @ S(0.16, 0.04, 0.02), hc)
    return hands

def eyes(tris, hd, face, hc, t, blink):
    shut = blink and (t % 3.7) < 0.12
    for sx in (-0.075, 0.075):
        box(tris, hd @ T(sx, 0.03, 0.163) @ S(0.045, 0.012 if shut else 0.055, 0.01), (24, 24, 30), True)
    tilt = {'worried': -0.4, 'mad': 0.4, 'shock': 0.0}.get(face, 0.0)
    up = 0.13 if face in ('shock', 'worried') else 0.1
    for sx in (-0.075, 0.075):
        box(tris, hd @ T(sx, up, 0.163) @ Rz(tilt * (1 if sx > 0 else -1)) @ S(0.08, 0.018, 0.01), hc if hc != (205, 205, 210) else (150, 150, 155))
    mouth = {'smile': (0.11, 0.022), 'big': (0.12, 0.05), 'o': (0.05, 0.06), 'shock': (0.06, 0.08), 'flat': (0.08, 0.014),
             'worried': (0.07, 0.016), 'mad': (0.09, 0.016)}.get(face, (0.1, 0.02))
    box(tris, hd @ T(0, -0.1, 0.163) @ S(mouth[0], mouth[1], 0.01), (110, 40, 40), True)
    if face in ('smile', 'big'):  # corners curl up
        for sx in (-1, 1): box(tris, hd @ T(sx * mouth[0] / 2, -0.09, 0.163) @ Rz(sx * 0.7) @ S(0.03, 0.018, 0.01), (110, 40, 40), True)

def hair(tris, hd, style, col, clip):
    if style == 'bald':
        for sx in (-1, 1): box(tris, hd @ T(sx * 0.17, 0.0, -0.03) @ S(0.03, 0.12, 0.22), col)
        return
    box(tris, hd @ T(0, 0.2, -0.01) @ S(0.37, 0.07, 0.35), col)  # cap
    if style in ('long', 'ponytail', 'bun', 'swept', 'curly'):
        box(tris, hd @ T(0, 0.08, -0.17) @ S(0.37, 0.28, 0.05), col)  # back
    if style == 'long':
        box(tris, hd @ T(0, -0.12, -0.16) @ S(0.4, 0.42, 0.07), col)
        for sx in (-1, 1): box(tris, hd @ T(sx * 0.19, -0.04, 0.0) @ S(0.05, 0.4, 0.3), col)
        box(tris, hd @ T(0, 0.17, 0.15) @ S(0.34, 0.06, 0.05), col)  # bangs
    elif style == 'curly':
        for k in range(10):
            a = 2 * math.pi * k / 10
            if math.sin(a) > 0.2: continue  # no curls over the face
            box(tris, hd @ T(0.2 * math.cos(a), 0.12 + 0.1 * math.sin(a * 2), -0.04 + 0.16 * math.sin(a)) @ Ry(a) @ S(0.13, 0.13, 0.13), col)
        box(tris, hd @ T(0, 0.23, 0) @ S(0.3, 0.1, 0.3), col)
    elif style == 'ponytail':
        box(tris, hd @ T(0, 0.12, -0.22) @ Rx(0.5) @ S(0.1, 0.32, 0.1), col)
        for sx in (-1, 1): box(tris, hd @ T(sx * 0.18, 0.08, -0.02) @ S(0.03, 0.18, 0.28), col)
    elif style == 'bun':
        box(tris, hd @ T(0, 0.26, -0.1) @ S(0.16, 0.13, 0.16), col)
        for sx in (-1, 1): box(tris, hd @ T(sx * 0.18, 0.08, -0.02) @ S(0.03, 0.18, 0.28), col)
    elif style == 'swept':
        box(tris, hd @ T(-0.04, 0.24, 0.08) @ Rz(0.25) @ S(0.3, 0.07, 0.18), col)
        for sx in (-1, 1): box(tris, hd @ T(sx * 0.18, 0.08, -0.02) @ S(0.03, 0.16, 0.26), col)
    if clip: box(tris, hd @ T(0.14, 0.17, 0.1) @ S(0.07, 0.04, 0.05), clip)

# ---------- camera + raster ----------
LIGHT = np.array([0.4, 0.8, 0.45]); LIGHT /= np.linalg.norm(LIGHT)
NEAR = 0.3

def raster(tris, eye, at, sky=SKY_DAY, fov=50):
    """Z-buffered flat-shaded raster at 270x480, vertices snapped to whole pixels, then dithered and scaled up."""
    eye, at = np.array(eye, float), np.array(at, float)
    f = at - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    R = np.array([r, u, -f])
    k = np.linspace(0, 1, LH)[:, None, None]
    col = (np.array(sky[0], float) + (np.array(sky[1], float) - sky[0]) * k).repeat(LW, axis=1)
    zb = np.zeros((LH, LW))  # 1/z: bigger is nearer (perspective-correct)
    fy = 1 / math.tan(math.radians(fov) / 2); fx = fy * LH / LW
    work = []
    for v, c0, em in tris:  # clip against the near plane so big floors and walls don't vanish
        c = (v - eye) @ R.T
        z = -c[:, 2]
        if (z >= NEAR).all(): work.append((c, v, c0, em)); continue
        if (z < NEAR).all(): continue
        poly = []
        for j in range(3):
            a, b = c[j], c[(j + 1) % 3]; za, zb_ = -a[2], -b[2]
            if za >= NEAR: poly.append(a)
            if (za >= NEAR) != (zb_ >= NEAR): poly.append(a + (b - a) * (za - NEAR) / (za - zb_))
        for j in range(1, len(poly) - 1): work.append((np.array([poly[0], poly[j], poly[j + 1]]), v, c0, em))
    for c, v, c0, em in work:
        z = -c[:, 2]
        sx = np.round((c[:, 0] / z * fx * 0.5 + 0.5) * LW)
        sy = np.round((0.5 - c[:, 1] / z * fy * 0.5) * LH)
        area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
        if area >= 0: continue  # back face (outward normals are CCW in world, CW on the y-down screen)
        x0, x1 = int(max(0, sx.min())), int(min(LW - 1, sx.max())); y0, y1 = int(max(0, sy.min())), int(min(LH - 1, sy.max()))
        if x0 > x1 or y0 > y1: continue
        if em: shade = c0
        else:
            n = np.cross(v[1] - v[0], v[2] - v[0]); n /= (np.linalg.norm(n) or 1)
            kk = 0.72 + 0.32 * max(0.0, float(n @ LIGHT))
            shade = tuple(min(255, ch * kk) for ch in c0)
        py, px = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
        w0 = ((sx[1] - px) * (sy[2] - py) - (sx[2] - px) * (sy[1] - py)) / area
        w1 = ((sx[2] - px) * (sy[0] - py) - (sx[0] - px) * (sy[2] - py)) / area
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any(): continue
        depth = w0 / z[0] + w1 / z[1] + w2 / z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m = inside & (depth > sub)
        sub[m] = depth[m]
        col[y0:y1 + 1, x0:x1 + 1][m] = shade
    by = np.tile(BAYER, (LH // 4 + 1, LW // 4 + 1))[:LH, :LW, None]
    a = np.clip(np.round(col / 255 * 15 + by) / 15 * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(a).resize((W, H), Image.NEAREST)

# ---------- captions ----------
def outlined(d, xy, s, size, fill, sw=12, anchor='mm'):
    d.text(xy, s, font=font(size), fill=fill, stroke_width=sw, stroke_fill=BLACK, anchor=anchor)

def captions(img, ep, words, t):
    d = ImageDraw.Draw(img)
    last = words[-1][2] / 1000
    if t < last + 0.4:
        cur = [w for w in words if w[1] / 1000 <= t + 0.04]
        if cur and t < cur[-1][2] / 1000 + 0.6:
            word = cur[-1][0].strip('.,?!').upper()
            k = min(1, (t - cur[-1][1] / 1000) / 0.08)
            col = YEL if word.lower().strip('.') in ep.KEY else WHITE
            size = 150 if len(word) <= 8 else int(150 * 8 / len(word))
            outlined(d, (W / 2, 1480), word, int(size * (0.8 + 0.2 * k)), col, 14)
    else:
        k = min(1, (t - last - 0.4) / 0.25)
        for j, line in enumerate(ep.END_CARD):
            outlined(d, (W / 2, 1400 + j * 130), line, int((96 if j == 0 else 120) * (0.6 + 0.4 * k)), WHITE if j == 0 else YEL, 13)

# ---------- render ----------
def frame(ep, words, t):
    k = max(j for j, s in enumerate(ep.SHOTS) if s[0] <= t)
    t0, fn = ep.SHOTS[k]
    tris, eye, at, sky = fn(t, t - t0)
    img = raster(tris, eye, at, sky)
    if hasattr(ep, 'overlay'): img = ep.overlay(img, t) or img
    captions(img, ep, words, t)
    return img

def main(ep, preview_times):
    here = os.path.dirname(os.path.abspath(ep.__file__))
    words = json.load(open(here + '/voice/words.json'))
    end = words[-1][2] / 1000 + ep.TAIL
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'preview':
        ims = [frame(ep, words, t).resize((270, 480), Image.NEAREST) for t in preview_times]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for j, im in enumerate(ims): sheet.paste(im, (270 * j, 0))
        os.makedirs(here + '/out', exist_ok=True); sheet.save(here + '/out/preview.png'); print('out/preview.png')
        return
    n, tmp = int(end * FPS), here + '/tmp_render.mp4'
    sfx = getattr(ep, 'SFX', [])
    ins, filt = ['-i', here + '/voice/full.wav'], ['[1:a]apad[v]']
    for j, (tp, src) in enumerate(sfx):
        ins += ['-f', 'lavfi', '-i', src]
        filt.append(f'[{j + 2}:a]adelay={int(tp * 1000)}:all=1,volume=0.6[s{j}]')
    mixin = '[v]' + ''.join(f'[s{j}]' for j in range(len(sfx)))
    filt.append(f'{mixin}amix=inputs={len(sfx) + 1}:normalize=0:duration=first[a]')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          *ins, '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', f'{end:.2f}', '-movflags', '+faststart', tmp],
                         stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(frame(ep, words, f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    os.replace(tmp, here + '/short.mp4'); print('short.mp4', round(end, 1), 's')
