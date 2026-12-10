"""The Shoe Drop, Part 1 (low-poly style). Usage: make.py preview | render"""
import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import lowpoly as L
from lowpoly import T, S, Rx, Ry, Rz, box, cyl, ball, person, pose, mix, SKY_DAY, SKY_NIGHT
from PIL import ImageDraw, Image
import numpy as np

KEY = {'shoe', 'porch', 'red', 'sneaker', 'boot', 'slipper', 'heel', 'baby', 'never', 'pair', 'nobody', 'camera', '5:12', 'lands', 'sky', 'eleven'}
END_CARD = ['FOLLOW FOR', 'PART 2']
TAIL = 2.8
SFX = [(28.1, "anoisesrc=d=0.3:c=brown:a=0.9,lowpass=f=260,afade=t=out:st=0:d=0.3"),
       (35.2, "aevalsrc='0.18*sin(2*PI*196*t)+0.14*sin(2*PI*207*t)':d=1.8:s=44100,afade=t=out:st=0.6:d=1.2")]

WOOD, CREAM, DOOR, TRIM = (160, 112, 72), (238, 226, 200), (120, 70, 44), (250, 250, 250)

def dim(c, night): return tuple(int(v * (0.6 if night else 1)) for v in c)

def porch(tris, night=False, light=False):
    L.ground(tris, dim((96, 170, 70), night), dim((84, 150, 62), night))
    box(tris, T(0, 1.6, -1.2) @ S(6.4, 3.2, 0.3), dim(CREAM, night))  # house front
    box(tris, T(0, 1.15, -1.03) @ S(1.04, 2.1, 0.06), dim(TRIM, night))
    box(tris, T(0, 1.15, -1.0) @ S(0.9, 1.95, 0.06), dim(DOOR, night))
    box(tris, T(0.32, 1.1, -0.96) @ S(0.07, 0.07, 0.06), dim((220, 190, 80), night))  # knob
    for x in (-1.9, 1.9):
        box(tris, T(x, 1.7, -1.04) @ S(1.0, 0.9, 0.05), dim(TRIM, night))
        box(tris, T(x, 1.7, -1.0) @ S(0.86, 0.76, 0.05), (255, 214, 120) if light else dim((150, 200, 235), night), light)
    box(tris, T(0, 0.15, 0.0) @ S(5.6, 0.3, 2.4), dim(WOOD, night))  # porch floor
    for z, y in ((1.45, 0.1), (1.35, 0.2)): box(tris, T(0, y, z) @ S(1.6, 0.1 + y, 0.3), dim((140, 98, 62), night))
    box(tris, T(0, 3.25, -1.1) @ S(6.6, 0.18, 0.6), dim((170, 70, 60), night))  # roof edge
    for x in (-1.8, 1.8): box(tris, T(x, 0.75, 1.05) @ S(1.6, 0.08, 0.08), dim(TRIM, night))  # railings
    box(tris, T(0.7, 2.0, -1.0) @ S(0.16, 0.22, 0.1), (255, 230, 140) if light else dim((200, 200, 190), night), light)  # porch light
    box(tris, T(0, 0.31, -0.35) @ S(1.0, 0.02, 0.6), dim((180, 60, 50), night))  # doormat
    box(tris, T(0, 0.02, 3.5) @ S(1.2, 0.04, 4.0), dim((170, 170, 160), night))  # path
    box(tris, T(0, 0.01, 6.5) @ S(14, 0.02, 2.2), dim((70, 72, 80), night))  # street

def shoe(tris, M, kind):
    if kind == 'sneaker':
        box(tris, M @ T(0, 0.025, 0) @ S(0.13, 0.05, 0.3), (245, 245, 245))
        box(tris, M @ T(0, 0.1, -0.03) @ S(0.12, 0.11, 0.22), (220, 40, 40))
        box(tris, M @ T(0, 0.12, 0.07) @ S(0.06, 0.05, 0.08), (245, 245, 245))
    elif kind == 'boot':
        box(tris, M @ T(0, 0.03, 0.02) @ S(0.14, 0.06, 0.32), (60, 40, 30))
        box(tris, M @ T(0, 0.2, -0.07) @ S(0.13, 0.32, 0.14), (130, 84, 50))
        box(tris, M @ T(0, 0.1, 0.06) @ S(0.13, 0.1, 0.14), (130, 84, 50))
    elif kind == 'slipper':
        box(tris, M @ T(0, 0.05, 0) @ S(0.15, 0.1, 0.3), (250, 170, 200))
        ball(tris, M @ T(0, 0.12, 0.1) @ S(0.09, 0.09, 0.09), (255, 230, 240))
    elif kind == 'heel':
        box(tris, M @ T(0, 0.05, 0.08) @ S(0.1, 0.05, 0.16), (30, 30, 34))
        box(tris, M @ T(0, 0.09, -0.06) @ Rx(-0.5) @ S(0.1, 0.03, 0.18), (30, 30, 34))
        box(tris, M @ T(0, 0.07, -0.13) @ S(0.025, 0.14, 0.025), (30, 30, 34))
    else:  # baby
        box(tris, M @ T(0, 0.015, 0) @ S(0.07, 0.03, 0.14), (245, 245, 245))
        box(tris, M @ T(0, 0.05, -0.01) @ S(0.065, 0.06, 0.1), (110, 170, 240))

def tripod(tris, x, y, z, night):
    for a in (0, 2.1, 4.2):
        box(tris, T(x, y, z) @ Ry(a) @ T(0, 0.35, 0.1) @ Rx(0.3) @ S(0.03, 0.75, 0.03), (40, 40, 44))
    box(tris, T(x, y + 0.78, z) @ S(0.22, 0.15, 0.14), (30, 30, 34))
    cyl(tris, T(x, y + 0.78, z + 0.1) @ Rx(math.pi / 2) @ S(0.1, 0.1, 0.1), (20, 20, 24), 6)
    box(tris, T(x + 0.07, y + 0.83, z + 0.075) @ S(0.03, 0.03, 0.01), (255, 40, 40), True)

def houses(tris):
    L.ground(tris)
    box(tris, T(0, 0.01, 1.6) @ S(14, 0.02, 1.6), (170, 170, 160))  # sidewalk
    for x, col, roof in ((-3.2, (200, 220, 240), (60, 80, 120)), (0, (240, 214, 170), (160, 60, 50)), (3.2, (210, 236, 200), (80, 110, 70))):
        box(tris, T(x, 1.3, -1.5) @ S(2.8, 2.6, 2.0), col)
        box(tris, T(x, 2.75, -1.5) @ S(3.0, 0.3, 2.2), roof)
        box(tris, T(x, 0.9, -0.48) @ S(0.7, 1.6, 0.05), DOOR)

def stars(tris):
    for j in range(40):
        x, y = (j * 7.3) % 14 - 7, 3 + (j * 3.7) % 6
        box(tris, T(x, y, -8) @ S(0.05, 0.05, 0.01), (240, 240, 255), True)

WD = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/voice/words.json'))
def at(i): return WD[i][1] / 1000

MIA_DOOR = T(0, 0.3, -0.62)

def shot_a(t, u):  # wide: she opens the door and looks down at a shoe on the mat
    tris = []; porch(tris)
    person(tris, MIA_DOOR, 'mia', mix(pose('stand'), pose('look_down'), u / 0.8), 'flat', t)
    shoe(tris, T(0.1, 0.32, -0.2) @ Ry(0.4), 'sneaker')
    return tris, (1.3, 1.5, 3.4), (0, 1.0, -0.3), SKY_DAY

def shot_b(t, u):  # low close-up: one red sneaker
    tris = []; porch(tris)
    person(tris, MIA_DOOR, 'mia', pose('look_down'), 'flat', t)
    shoe(tris, T(0.1, 0.32, -0.2) @ Ry(0.4), 'sneaker')
    return tris, (0.55 - 0.1 * u, 0.6, 0.9), (0.05, 0.4, -0.2), SKY_DAY

def shot_c(t, u):  # she holds it up: not mine
    tris = []; porch(tris)
    l, r = person(tris, MIA_DOOR, 'mia', mix(pose('look_down'), pose('hold'), u / 0.4), 'worried', t)
    shoe(tris, T(*L.pos(r)) @ T(0, -0.08, 0.05) @ Ry(1.2), 'sneaker')  # held upright, side-on, so the red shows
    return tris, (0.1, 1.5, 1.7), (0, 1.35, -0.4), SKY_DAY

def shot_d(t, u):  # next morning: a boot
    tris = []; porch(tris)
    person(tris, MIA_DOOR, 'mia', mix(pose('look_down'), pose('hips'), u / 0.5), 'mad' if t > at(22) else 'flat', t)
    shoe(tris, T(-0.1, 0.32, -0.15) @ Ry(-0.3), 'boot')
    return tris, (-1.6, 1.6, 4.0), (0, 1.0, -0.3), SKY_DAY

ROW = [('sneaker', -0.46, 0), ('boot', -0.23, 0), ('slipper', 0.0, 26), ('heel', 0.23, 28), ('baby', 0.44, 32)]

def shoe_row(tris, t, y=0.32, z=0.6):
    for kind, x, wi in ROW:
        if t < at(wi): continue
        k = min(1, (t - at(wi)) / 0.25)
        shoe(tris, T(x, y + 0.4 * (1 - k), z) @ Ry(0.2 * math.sin(x * 5)), kind)

def shot_e(t, u):  # the shoes pile up one by one
    tris = []; porch(tris); shoe_row(tris, t)
    return tris, (0.25 - 0.15 * u / 5, 1.0, 2.5), (0, 0.35, 0.5), SKY_DAY

def shot_f(t, u):  # she sits on the step next to the odd shoes
    tris = []; porch(tris)
    person(tris, T(-0.2, 0.3, 0.9), 'mia', pose('sit'), 'worried', t)
    for kind, x, _ in ROW: shoe(tris, T(x * 0.6 + 0.9, 0.32, 0.75) @ Ry(0.3 * x), kind)
    return tris, (0.3, 1.1, 4.0), (0.2, 0.7, 0.8), SKY_DAY

def shot_g(t, u):  # the neighbours: everyone has both shoes on
    tris = []; houses(tris)
    shr = mix(pose('look_down'), pose('shrug'), (t - at(43)) / 0.3)
    for who, x in (('dave', -0.85), ('zoe', 0.0), ('walt', 0.85)):
        person(tris, T(x, 0, 0.3), who, shr, 'flat' if t > at(43) else 'smile', t)
    return tris, (0, 1.4, 5.8 - 0.4 * u / 4), (0, 1.0, 0), SKY_DAY

def shot_h(t, u):  # night: she sets up a camera on the porch
    tris = []; porch(tris, night=True, light=True); stars(tris)
    person(tris, T(0.4, 0.3, 0.2) @ Ry(0.6), 'mia', pose('hold2'), 'mad', t)
    tripod(tris, 1.05, 0.3, 0.75, True)
    return tris, (2.6, 1.5, 3.4), (0.8, 1.0, 0.4), SKY_NIGHT

LAND = at(61)

def cctv_tris(t, falling=True):
    tris = []; porch(tris, night=True, light=True)
    if t >= LAND - 1.2:
        drop = max(0.0, LAND - t) * 3.2
        bounce = 0.08 * abs(math.sin((t - LAND) * 12)) * math.exp(-(t - LAND) * 5) if t > LAND else 0
        shoe(tris, T(0.15, 0.32 + drop + bounce, -0.15) @ Ry(t * 3 if t < LAND else 0.9) @ Rx(t * 4 if t < LAND else 0), 'sneaker')
    return tris

def shot_i(t, u):  # CCTV, high angle on the mat: a shoe drops out of nowhere
    return cctv_tris(t), (1.1, 2.7, 1.6), (0, 0.3, -0.4), SKY_NIGHT

def shot_j(t, u):  # CCTV, wide over the yard: nobody comes, nobody goes
    return cctv_tris(t), (0.9, 2.75, 0.9), (0, 0.4, 5.0), SKY_NIGHT

def shot_k(t, u):  # tilt up to the night sky; a black feather drifts down
    tris = []; porch(tris, night=True, light=True); stars(tris)
    k = min(1, u / 1.0)
    fy = 4.5 - 0.9 * u
    box(tris, T(0.2 + 0.25 * math.sin(u * 3), fy, 1.6) @ Rz(0.6 * math.sin(u * 3)) @ S(0.05, 0.32, 0.01), (20, 20, 26))
    return tris, (0, 1.2, 4.2), (0, 1.3 + 3.8 * k, 1.6 - 1.0 * k), SKY_NIGHT

def shot_l(t, u):  # her face, looking up
    tris = []; porch(tris, night=True, light=True)
    person(tris, MIA_DOOR, 'mia', pose('look_up', head=-0.3), 'shock', t, blink=False)
    return tris, (0.1, 1.45, 1.2), (0, 1.6, -0.6), SKY_NIGHT

SHOTS = [(0.0, shot_a), (at(10) - 0.1, shot_b), (at(12) - 0.1, shot_c), (at(17) - 0.1, shot_d), (at(24) - 0.1, shot_e),
         (at(34) - 0.1, shot_f), (at(39) - 0.1, shot_g), (at(48) - 0.1, shot_h), (at(56) - 0.1, shot_i),
         (at(71) - 0.1, shot_k), (at(73) - 0.05, shot_l)]

def overlay(img, t):
    """CCTV look for the camera shots: green-grey, scanlines, REC and a timestamp."""
    if not (SHOTS[8][0] <= t < SHOTS[9][0]): return img
    a = np.asarray(img, float).mean(axis=2, keepdims=True)
    a = np.concatenate([a * 0.9, a * 1.25, a * 0.9], axis=2) + 20
    a[::8] *= 0.75
    img = Image.fromarray(np.clip(a + np.random.default_rng(int(t * 30)).normal(0, 6, a.shape), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    if int(t * 2) % 2: d.ellipse([60, 300, 100, 340], fill=(230, 40, 40))
    L.outlined(d, (120, 320), 'REC', 52, (255, 255, 255), 6, 'lm')
    secs = 2 + int(t - SHOTS[8][0])
    L.outlined(d, (L.W - 60, 320), f'05:12:{secs:02d} AM', 52, (255, 255, 255), 6, 'rm')
    return img

if __name__ == '__main__':
    L.main(sys.modules[__name__], [1.5, 3.4, 6.0, 9.5, 15.2, 17.5, 21.6, 24.5, 28.6, 31.5, 34.4, 36.5])
