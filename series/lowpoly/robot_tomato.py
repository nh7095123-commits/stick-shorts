"""Low-poly PS1-style demo: the robot who just wants to grow tomatoes.
A tiny software renderer (numpy + Pillow): flat-shaded triangles drawn at 270x480 with screen-space vertex
snapping (the PS1 wobble) and an ordered dither, scaled 4x with nearest-neighbour. Captions are drawn
afterwards at full resolution, one big word at a time.  Usage: robot_tomato.py [preview|render]"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LW, LH, SCALE, FPS = 270, 480, 4, 30
W, H = LW * SCALE, LH * SCALE
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
font = lambda s: ImageFont.truetype(FONT, s)
WORDS = json.load(open(HERE + '/voice/words.json'))  # [word, start_ms, end_ms]
END = WORDS[-1][2] / 1000 + 2.8  # hold the question ~2.5 s
YEL = (255, 214, 40)
KEY = {'robots', 'except', 'tomatoes', 'seed', 'waters', 'again', 'tomato', 'best', 'farm'}
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5)

# ---------- matrices ----------
def T(x, y, z): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y, z): return np.diag([x, y, z, 1.0])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])

# ---------- meshes: each tri is (3x3 world verts, colour, emissive) ----------
BOX = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * 0.5
BOX_F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 6, 2), (3, 7, 6), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]

def xf(M, v): return (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]

def box(tris, M, col, em=False):
    v = xf(M, BOX)
    for f in BOX_F: tris.append((v[list(f)], col, em))

def cyl(tris, M, col, n=8, em=False):
    """Unit cylinder (radius 0.5, height 1, centred) with n flat sides."""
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
    for k in range(n):
        j = (k + 1) % n
        tris.append((np.array([base[k], tip, base[j]]), col, False))

def ball(tris, M, col, em=False):
    """Low-poly sphere: an octahedron subdivided once (32 faces)."""
    v = [np.array(p, float) for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    faces = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (0, 4, 3), (4, 1, 3), (1, 5, 3), (5, 0, 3)]
    for a, b, c in faces:
        A, B, C = v[a], v[b], v[c]
        ab, bc, ca = [(p + q) / np.linalg.norm(p + q) for p, q in ((A, B), (B, C), (C, A))]
        for tri in ((A, ab, ca), (ab, B, bc), (ca, bc, C), (ab, bc, ca)):
            tris.append((xf(M, np.array(tri) * 0.5), col, em))

# ---------- the robot ----------
POSES = {  # arms: (raise L, raise R, forward L, forward R) radians; bend: lean forward; crouch: drop; jump: hop height
    'menace': dict(aL=2.6, aR=2.6, fL=0.3, fR=0.3, bend=0, crouch=0, head=0.15),
    'wave':   dict(aL=0.2, aR=2.7, fL=0, fR=0, bend=0, crouch=0, head=-0.15),
    'hold':   dict(aL=0.5, aR=0.5, fL=1.2, fR=1.2, bend=0.1, crouch=0, head=0.25),
    'plant':  dict(aL=0.2, aR=0.3, fL=1.6, fR=1.9, bend=0.75, crouch=0.25, head=0.3),
    'water':  dict(aL=0.15, aR=0.3, fL=0.2, fR=1.5, bend=0.25, crouch=0, head=0.35),
    'look':   dict(aL=0.15, aR=0.15, fL=0, fR=0, bend=0, crouch=0, head=-0.35),
    'point':  dict(aL=0.15, aR=0.3, fL=0, fR=1.4, bend=0.05, crouch=0, head=0.1),
    'cheer':  dict(aL=2.8, aR=2.8, fL=0, fR=0, bend=-0.1, crouch=0, head=-0.3),
    'offer':  dict(aL=0.2, aR=0.4, fL=0, fR=1.3, bend=0, crouch=0, head=-0.1),
}
WHITE, SHELL2, VISOR, METAL = (236, 238, 244), (200, 204, 214), (30, 34, 46), (150, 154, 166)
STRAW, STRAW2 = (232, 192, 96), (200, 156, 70)

def robot(tris, M, p, t, eyes, hat=0.0, held=None):
    """Draws the robot at matrix M with pose dict p; returns the world position of the right hand."""
    walk = 0
    base = M @ T(0, -p['crouch'], 0)
    for sx, s in ((-0.16, 1), (0.16, -1)):  # legs
        box(tris, base @ T(sx, 0.35, 0) @ S(0.2, 0.7, 0.22), SHELL2)
        box(tris, base @ T(sx, 0.04, 0.05) @ S(0.24, 0.1, 0.34), METAL)  # feet
    hip = base @ T(0, 0.7, 0) @ Rx(p['bend'])
    box(tris, hip @ T(0, 0.32, 0) @ S(0.64, 0.62, 0.44), WHITE)
    box(tris, hip @ T(0, 0.36, 0.23) @ S(0.14, 0.14, 0.04), eyes, True)  # chest light
    hands = []
    for side, a, f in ((-1, p['aL'], p['fL']), (1, p['aR'], p['fR'])):
        sh = hip @ T(side * 0.4, 0.56, 0) @ Rz(side * a) @ Rx(-f)
        box(tris, sh @ T(0, -0.28, 0) @ S(0.15, 0.56, 0.15), SHELL2)
        box(tris, sh @ T(0, -0.6, 0) @ S(0.2, 0.14, 0.2), METAL)  # hand
        hands.append(sh @ T(0, -0.66, 0))
    nod = math.sin(t * 2.2) * 0.05
    head = hip @ T(0, 0.66, 0) @ Rx(p['head'] + nod)
    box(tris, head @ T(0, 0.2, 0) @ S(0.56, 0.42, 0.46), WHITE)
    box(tris, head @ T(0, 0.2, 0.23) @ S(0.46, 0.22, 0.03), VISOR)
    for ex in (-0.11, 0.11): box(tris, head @ T(ex, 0.2, 0.27) @ S(0.09, 0.09, 0.02), eyes, True)
    box(tris, head @ T(0, 0.5, 0) @ S(0.04, 0.2, 0.04), METAL)
    box(tris, head @ T(0, 0.62, 0) @ S(0.08, 0.08, 0.08), eyes if int(t * 3) % 2 else WHITE, True)
    if hat > 0:  # straw hat drops on
        hm = head @ T(0, 0.45 + 0.8 * (1 - hat), 0) @ Rz(0.12)
        cyl(tris, hm @ S(0.9, 0.04, 0.9), STRAW, 8)
        cyl(tris, hm @ T(0, 0.1, 0) @ S(0.46, 0.18, 0.46), STRAW2, 8)
    return [h @ np.array([0, 0, 0, 1.0]) for h in hands], hands

# ---------- the set ----------
GRASS, GRASS2, SOIL, WOOD, LEAF, RED = (96, 170, 70), (84, 150, 62), (120, 80, 52), (150, 100, 62), (70, 150, 60), (226, 50, 44)

def scenery(tris):
    for z in np.arange(-6, 6, 1.0):  # ground tiles, checker for depth
        for x in np.arange(-6, 6, 1.0):
            col = GRASS if (int(x) + int(z)) % 2 else GRASS2
            tris.append((np.array([[x, 0, z], [x + 1, 0, z], [x + 1, 0, z + 1]]), col, False))
            tris.append((np.array([[x, 0, z], [x + 1, 0, z + 1], [x, 0, z + 1]]), col, False))
    for x in np.arange(-5.5, 6, 0.8):  # picket fence behind
        box(tris, T(x, 0.55, -3.2) @ S(0.5, 1.1, 0.08), WOOD)
        tris  # pickets
    box(tris, T(0, 0.75, -3.25) @ S(12, 0.12, 0.06), (130, 86, 54))
    box(tris, T(-3.6, 1.0, -4.6) @ S(2.6, 2.0, 2.0), (236, 226, 204))  # farmhouse
    for sgn in (-1, 1):
        tris.append((np.array([[-4.9, 2.0, -3.6], [-2.3, 2.0, -3.6], [-3.6, 3.0, -3.6]]), (180, 60, 50), False))
    box(tris, T(-3.6, 2.4, -4.6) @ Rz(0) @ S(2.8, 0.9, 2.1) @ T(0, 0, 0), (180, 60, 50))
    for x, z, h in ((3.2, -4.5, 2.4), (4.6, -3.9, 1.9), (2.0, -5.2, 2.8)):  # trees
        cyl(tris, T(x, 0.35, z) @ S(0.2, 0.7, 0.2), WOOD, 6)
        cone(tris, T(x, 0.6, z) @ S(1.3, h, 1.3), (60, 130, 70))
    box(tris, T(0.9, 0.05, 0.6) @ S(1.0, 0.1, 0.8), SOIL)  # the garden patch

def plant(tris, grow, tomato):
    if grow <= 0: return
    x, z = 0.9, 0.6
    h = 0.05 + 1.1 * grow
    box(tris, T(x, 0.1 + h / 2, z) @ S(0.05, h, 0.05), LEAF)
    for k in range(int(1 + 4 * grow)):
        y = 0.18 + k * h / 5
        box(tris, T(x + (0.13 if k % 2 else -0.13), y, z) @ Ry(k) @ S(0.24, 0.03, 0.12), LEAF)
    if tomato: ball(tris, T(x + 0.14, 0.15 + h * 0.7, z + 0.05) @ S(0.24, 0.22, 0.24) * 1, RED)

# ---------- camera + raster ----------
def look(eye, at):
    f = np.array(at, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return np.array([r, u, -f]), np.array(eye, float)

LIGHT = np.array([0.4, 0.8, 0.45]); LIGHT /= np.linalg.norm(LIGHT)

def raster(tris, cam, fov=50):
    R, eye = cam
    img = Image.new('RGB', (LW, LH)); d = ImageDraw.Draw(img)
    for y in range(LH):  # dusk-to-day sky gradient
        u = y / LH; d.line([(0, y), (LW, y)], fill=(int(150 + 60 * u), int(140 + 80 * u), int(220 - 10 * u)))
    fy = 1 / math.tan(math.radians(fov) / 2); fx = fy * LH / LW
    out = []
    for v, col, em in tris:
        c = (v - eye) @ R.T  # camera space, looking down -z
        if (c[:, 2] > -0.1).any(): continue
        sx = np.round((c[:, 0] / -c[:, 2] * fx * 0.5 + 0.5) * LW)  # snapped to whole pixels: the wobble
        sy = np.round((0.5 - c[:, 1] / -c[:, 2] * fy * 0.5) * LH)
        area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
        if area <= 0: continue  # back face
        if em: shade = col
        else:
            n = np.cross(v[1] - v[0], v[2] - v[0]); n /= (np.linalg.norm(n) or 1)
            k = 0.72 + 0.32 * max(0.0, float(n @ LIGHT))
            shade = tuple(int(min(255, ch * k)) for ch in col)
        out.append((-c[:, 2].mean(), list(zip(sx, sy)), shade))
    for _, pts, shade in sorted(out, key=lambda o: -o[0]):  # painter's algorithm, far to near
        d.polygon(pts, fill=shade)
    a = np.asarray(img, float)
    by = np.tile(BAYER, (LH // 4 + 1, LW // 4 + 1))[:LH, :LW, None]
    a = np.clip(np.round(a / 255 * 15 + by) / 15 * 255, 0, 255).astype(np.uint8)  # 16 levels + ordered dither
    return Image.fromarray(a).resize((W, H), Image.NEAREST)

# ---------- the story ----------
def when(i): return WORDS[i][1] / 1000
BEATS = [  # (start, pose, camera eye, camera target, day label)
    (0.0, 'menace', (0.8, 1.3, 4.2), (0, 1.2, 0), None),
    (when(6) - 0.15, 'wave', (0, 1.7, 3.2), (0, 1.4, 0), None),
    (when(9) - 0.15, 'hold', (-1.4, 1.6, 3.2), (0, 1.2, 0), None),
    (when(15) - 0.15, 'plant', (2.8, 1.8, 3.2), (0.5, 0.6, 0.3), 'DAY 1'),
    (when(21) - 0.15, 'water', (2.6, 1.9, 3.4), (0.5, 0.8, 0.3), 'DAY 2'),
    (when(26) - 0.15, 'water', (-2.4, 1.4, 3.0), (0.5, 0.8, 0.3), 'DAY 3'),
    (when(32) - 0.15, 'look', (0.6, 1.4, 4.4), (0.5, 1.1, 0.2), 'DAY 40'),
    (when(34) - 0.15, 'point', (2.3, 1.4, 3.0), (0.7, 1.0, 0.4), 'DAY 40'),
    (when(36) - 0.15, 'cheer', (0.3, 1.3, 4.6), (0.3, 1.3, 0), 'DAY 40'),
    (when(41) - 0.15, 'offer', (0.4, 1.5, 3.6), (0.2, 1.2, 0), None),
]

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def frame(t):
    k = max(j for j, b in enumerate(BEATS) if b[0] <= t)
    t0, pose, eye, at, day = BEATS[k]
    prev = POSES[BEATS[max(0, k - 1)][1]]
    u = ease((t - t0) / 0.3)
    p = {key: prev[key] + (POSES[pose][key] - prev[key]) * u for key in prev}
    push = min(1, (t - t0) / 3) * 0.25  # slow push-in inside each shot
    e = np.array(eye, float); a = np.array(at, float); e = e + (a - e) * push * 0.3
    tris = []
    scenery(tris)
    grow = 0 if t < when(19) else (0.06 if t < when(30) else 1.0)
    plant(tris, grow, t >= when(34) - 0.2)
    jump = abs(math.sin((t - t0) * 7)) * 0.25 if pose == 'cheer' else 0
    hat = ease((t - when(6)) / 0.4) if t > when(6) else 0
    eyes = (255, 60, 60) if t < when(6) else (90, 190, 255)
    M = T(0.0, jump, 0) @ Ry(0.35)
    (_, hR), hands = robot(tris, M, p, t, eyes, hat)
    if pose == 'hold':  # a seed packet in both hands
        box(tris, hands[1] @ T(-0.2, -0.05, 0.05) @ S(0.22, 0.28, 0.03), (240, 220, 120))
    if pose == 'plant' and t < when(19):
        ball(tris, hands[1] @ T(0, -0.08, 0) @ S(0.06, 0.06, 0.06), (110, 80, 40))
    if pose == 'water':  # watering can and drops
        can = hands[1] @ T(0, -0.12, 0.1)
        cyl(tris, can @ S(0.26, 0.26, 0.26), (90, 140, 200), 7)
        box(tris, can @ T(0, 0.05, 0.22) @ Rx(0.8) @ S(0.05, 0.05, 0.3), (90, 140, 200))
        tip = (can @ T(0, -0.05, 0.36))[:3, 3]
        for j in range(5):
            v = ((t * 2.5 + j / 5) % 1)
            box(tris, T(tip[0], tip[1] - 0.8 * v, tip[2] + 0.1 * v) @ S(0.04, 0.07, 0.04), (140, 200, 255), True)
    if pose == 'offer':
        ball(tris, hands[1] @ T(0, -0.12, 0.05) @ S(0.24, 0.22, 0.24), RED)
    if pose == 'cheer':  # confetti
        for j in range(14):
            v = ((t * 0.8 + j / 14) % 1)
            box(tris, T(-1.2 + (j * 0.37) % 2.6, 2.6 - 2.4 * v, 0.6 - (j % 3) * 0.3) @ Rz(t * 4 + j) @ S(0.06, 0.06, 0.01),
                ((255, 214, 40), (226, 50, 44), (90, 190, 255))[j % 3], True)
    img = raster(tris, look(e, a))
    return overlay(img, t, day)

def outlined(d, xy, s, size, fill, sw=12, anchor='mm'):
    d.text(xy, s, font=font(size), fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

def overlay(img, t, day):
    d = ImageDraw.Draw(img)
    if day:
        outlined(d, (W / 2, 260), day, 96, YEL, 12)
    if t < WORDS[-1][1] / 1000 - 0.05:
        cur = [w for w in WORDS if w[1] / 1000 <= t + 0.04]
        if cur and t < cur[-1][2] / 1000 + 0.5:
            word = cur[-1][0].strip('.,?').upper()
            k = min(1, (t - cur[-1][1] / 1000) / 0.08)
            outlined(d, (W / 2, 1480), word, int(150 * (0.8 + 0.2 * k)), YEL if word.lower() in KEY else (255, 255, 255), 14)
    else:  # the question holds on its own
        k = ease((t - WORDS[-1][1] / 1000) / 0.3)
        outlined(d, (W / 2, 1360), 'WOULD YOU LET HIM', int(84 * (0.6 + 0.4 * k)), (255, 255, 255), 12)
        outlined(d, (W / 2, 1480), 'ON YOUR FARM?', int(110 * (0.6 + 0.4 * k)), YEL, 14)
    return img

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'preview':
        ts = [0.8, 3.0, 4.8, 7.8, 10.6, 13.1, 15.0, 16.2, 17.5, 21.5]
        ims = [frame(t).resize((270, 480), Image.NEAREST) for t in ts]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for j, im in enumerate(ims): sheet.paste(im, (270 * j, 0))
        sheet.save(HERE + '/preview.png'); print('preview.png')
    else:
        n = int(END * FPS)
        tmp = HERE + '/tmp_render.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', HERE + '/voice/full.wav', '-filter_complex', '[1:a]adelay=0:all=1,apad[a]', '-map', '0:v', '-map', '[a]',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                              '-t', str(END), '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for f in range(n): p.stdin.write(frame(f / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0
        os.replace(tmp, HERE + '/short.mp4'); print('short.mp4', round(END, 1), 's')
