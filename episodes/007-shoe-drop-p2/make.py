"""The Shoe Drop, Part 2 (low-poly style). Usage: make.py preview | render"""
import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import lowpoly as L
from lowpoly import T, S, Rx, Ry, Rz, box, cyl, ball, cone, person, pose, mix, SKY_DAY, SKY_DUSK
from PIL import Image
import numpy as np

KEY = {'shoe', 'sky', 'crow', 'pink', 'sandal', 'twice', 'knocking', "walt's", 'walt', 'nobody', 'same', 'red', 'doormat',
       'peanuts', 'peanut', 'paying', 'whose', 'shoes'}
END_CARD = ['FOLLOW FOR', 'PART 3']
TAIL = 2.8
TAP = "aevalsrc='0.5*sin(2*PI*900*t)*exp(-60*t)':d=0.12:s=44100"
SFX = [(0.85, "anoisesrc=d=0.3:c=brown:a=0.9,lowpass=f=260,afade=t=out:st=0:d=0.3"),
       (10.6, "anoisesrc=d=0.7:c=pink:a=0.5,bandpass=f=700:w=500,afade=t=in:d=0.3,afade=t=out:st=0.35:d=0.35"),
       (16.35, TAP), (17.25, TAP),
       (47.3, "aevalsrc='0.18*sin(2*PI*196*t)+0.14*sin(2*PI*207*t)':d=1.8:s=44100,afade=t=out:st=0.6:d=1.2")]

WOOD, CREAM, DOOR, TRIM = (160, 112, 72), (238, 226, 200), (120, 70, 44), (250, 250, 250)
WALT_HOUSE, WALT_DOOR = (200, 220, 240), (60, 110, 80)  # Walt's is the blue house (left in the street shot)
MAT = (180, 60, 50)

def porch(tris, house=CREAM, door=DOOR):
    """Same porch as Part 1 (dawn: lit windows); Walt's uses his own house and door colours with the same red mat."""
    L.ground(tris)
    box(tris, T(0, 1.6, -1.2) @ S(6.4, 3.2, 0.3), house)
    box(tris, T(0, 1.15, -1.03) @ S(1.04, 2.1, 0.06), TRIM)
    box(tris, T(0, 1.15, -1.0) @ S(0.9, 1.95, 0.06), door)
    box(tris, T(0.32, 1.1, -0.96) @ S(0.07, 0.07, 0.06), (220, 190, 80))
    for x in (-1.9, 1.9):
        box(tris, T(x, 1.7, -1.04) @ S(1.0, 0.9, 0.05), TRIM)
        box(tris, T(x, 1.7, -1.0) @ S(0.86, 0.76, 0.05), (255, 214, 120), True)
    box(tris, T(0, 0.15, 0.0) @ S(5.6, 0.3, 2.4), WOOD)
    for z, y in ((1.45, 0.1), (1.35, 0.2)): box(tris, T(0, y, z) @ S(1.6, 0.1 + y, 0.3), (140, 98, 62))
    box(tris, T(0, 3.25, -1.1) @ S(6.6, 0.18, 0.6), (170, 70, 60))
    for x in (-1.8, 1.8): box(tris, T(x, 0.75, 1.05) @ S(1.6, 0.08, 0.08), TRIM)
    box(tris, T(0, 0.31, -0.35) @ S(1.0, 0.02, 0.6), MAT)
    box(tris, T(0, 0.02, 3.5) @ S(1.2, 0.04, 4.0), (170, 170, 160))
    box(tris, T(0, 0.01, 6.5) @ S(14, 0.02, 2.2), (70, 72, 80))

def shoe(tris, M, kind):
    if kind == 'sneaker':
        box(tris, M @ T(0, 0.025, 0) @ S(0.13, 0.05, 0.3), (245, 245, 245))
        box(tris, M @ T(0, 0.1, -0.03) @ S(0.12, 0.11, 0.22), (220, 40, 40))
        box(tris, M @ T(0, 0.12, 0.07) @ S(0.06, 0.05, 0.08), (245, 245, 245))
    else:  # pink sandal: sole and two straps
        box(tris, M @ T(0, 0.02, 0) @ S(0.13, 0.04, 0.3), (250, 150, 190))
        for z in (-0.06, 0.07): box(tris, M @ T(0, 0.06, z) @ S(0.14, 0.05, 0.04), (240, 90, 150))

def crow(tris, M, flap=0.0, peck=0.0, beak_open=False):
    """Pepper: black crow, feet at the origin of M, facing +z. flap 0..1 opens the wings, peck 0..1 dips the head."""
    BLK, DK = (26, 26, 32), (44, 44, 54)
    body = M @ T(0, 0.17, 0) @ Rx(0.25 + 0.5 * peck)
    box(tris, body @ S(0.16, 0.15, 0.28), BLK)
    box(tris, body @ T(0, 0.02, -0.2) @ Rx(-0.3) @ S(0.12, 0.03, 0.2), DK)  # tail
    hd = body @ T(0, 0.08, 0.16) @ Rx(0.6 * peck)
    ball(tris, hd @ S(0.13, 0.13, 0.13), BLK)
    cone(tris, hd @ T(0, 0, 0.05) @ Rx(math.pi / 2) @ S(0.05, 0.11, 0.05), (60, 60, 66))
    for sx in (-0.05, 0.05): box(tris, hd @ T(sx, 0.025, 0.045) @ S(0.02, 0.02, 0.02), (240, 240, 250), True)
    for side in (-1, 1):
        wing = body @ T(side * 0.08, 0.04, 0) @ Rz(side * (0.15 + 1.3 * flap))
        box(tris, wing @ T(side * 0.12 * flap + side * 0.01, 0, -0.02) @ S(0.04 + 0.2 * flap, 0.025, 0.24), DK)
        box(tris, M @ T(side * 0.04, 0.05, 0.02) @ S(0.015, 0.1, 0.015), (70, 70, 74))

def mug(tris, M):
    cyl(tris, M @ S(0.09, 0.11, 0.09), (240, 240, 235))
    box(tris, M @ T(0.06, 0, 0) @ S(0.03, 0.06, 0.02), (240, 240, 235))

def houses(tris):
    L.ground(tris)
    box(tris, T(0, 0.01, 1.6) @ S(14, 0.02, 1.6), (170, 170, 160))
    for x, col, roof, door in ((-3.2, WALT_HOUSE, (60, 80, 120), WALT_DOOR), (0, (240, 214, 170), (160, 60, 50), DOOR),
                               (3.2, (210, 236, 200), (80, 110, 70), DOOR)):
        box(tris, T(x, 1.3, -1.5) @ S(2.8, 2.6, 2.0), col)
        box(tris, T(x, 2.75, -1.5) @ S(3.0, 0.3, 2.2), roof)
        box(tris, T(x, 0.9, -0.48) @ S(0.7, 1.6, 0.05), door)
        box(tris, T(x, 0.03, -0.25) @ S(0.8, 0.04, 0.4), MAT if x == -3.2 else (110, 110, 100))

def sign(tris, M):
    """Walt's sign, drawn not written: a shoe, an equals sign, a peanut."""
    box(tris, M @ T(0, 0.25, 0) @ S(0.04, 0.5, 0.04), (120, 84, 56))
    box(tris, M @ T(0, 0.62, 0) @ S(0.62, 0.32, 0.03), (245, 236, 210))
    shoe(tris, M @ T(-0.18, 0.58, 0.03) @ Rz(0) @ Ry(math.pi / 2) @ S(0.8, 0.8, 0.8), 'sneaker')
    for y in (0.6, 0.65): box(tris, M @ T(0.02, y, 0.03) @ S(0.1, 0.02, 0.01), (40, 40, 44))
    peanut(tris, M @ T(0.19, 0.62, 0.04) @ Rz(0.5))

def peanut(tris, M):
    for dy in (-0.035, 0.035): ball(tris, M @ T(0, dy, 0) @ S(0.06, 0.07, 0.06), (205, 160, 100))

def bowl(tris, M):
    cyl(tris, M @ T(0, 0.04, 0) @ S(0.3, 0.08, 0.3), (60, 100, 170), 10)
    for j in range(7):
        peanut(tris, M @ T(0.09 * math.cos(j * 0.9), 0.09, 0.09 * math.sin(j * 0.9)) @ Ry(j) @ Rz(1.4))

WD = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/voice/words.json'))
def at(i): return WD[i][1] / 1000

MAT_POS = (0, 0.32, -0.35)
STEP = T(-0.5, 0.3, 0.95)  # Mia sitting on the porch edge

def seated(tris, t, face='smile', sip=0.0):
    _, r = person(tris, STEP, 'mia', mix(pose('sit'), pose('sit', aR=0.25, fR=1.0 + 0.25 * sip, head=0.0), 1), face, t)
    mug(tris, r @ T(0, -0.02, 0.08))

def shot_a(t, u):  # recap: the shoe drops out of the sky onto the mat (moving from frame one)
    tris = []; porch(tris)
    land = 0.85
    drop = max(0.0, land - u) * 1.2  # starts in frame: never an empty first frame
    b = 0.08 * abs(math.sin((u - land) * 12)) * math.exp(-(u - land) * 5) if u > land else 0
    shoe(tris, T(0.15, 0.32 + drop + b, -0.15) @ Ry(u * 3 if u < land else 0.9) @ Rx(u * 4 if u < land else 0), 'sneaker')
    return tris, (1.1, 2.4 - 0.2 * u / 5, 1.8), (0, 0.3, -0.4), SKY_DUSK

def shot_b(t, u):  # 5 am: Mia waits on the porch with coffee, sky going light
    tris = []; porch(tris)
    seated(tris, t, 'flat', sip=0.5 + 0.5 * math.sin(u * 1.6))
    return tris, (1.6 - 0.2 * u / 4, 1.2, 3.6), (-0.3, 0.8, 0.4), SKY_DUSK

def crow_path(u, start, end, dur):
    k = min(1.0, u / dur); s = k * k * (3 - 2 * k)
    p = [start[j] + (end[j] - start[j]) * s for j in range(3)]
    p[1] += 0.6 * math.sin(math.pi * s) * (1 - s)
    return p, k

def shot_c(t, u):  # the crow swoops down to the porch with a pink sandal in its feet
    tris = []; porch(tris)
    seated(tris, t, 'o' if u > 1.2 else 'flat')
    (x, y, z), k = crow_path(u, (-3.5, 3.4, 3.0), (0.1, 0.8, 0.1), 2.6)
    M = T(x, y, z) @ Ry(math.atan2(0.1 - (-3.5), 0.1 - 3.0) * (1 - k) + 0.6 * k)
    crow(tris, M, flap=0.5 + 0.5 * math.sin(u * 14))
    shoe(tris, M @ T(0, -0.05, 0.05) @ Rx(0.2), 'sandal')
    return tris, (2.3, 1.3, 4.2), (-0.4, 1.1, 0.5), SKY_DUSK

def shot_d(t, u):  # low close: the sandal drops onto the mat, the crow hops down beside it
    tris = []; porch(tris)
    land = 0.45
    sy = 0.32 + max(0.0, land - u) * 2.0
    shoe(tris, T(0.05, sy, -0.3) @ Ry(0.5), 'sandal')
    cy = 0.32 + max(0.0, 0.9 - u) * 1.0
    crow(tris, T(-0.4, cy, -0.15) @ Ry(0.9), flap=max(0.0, 0.9 - u) * (0.5 + 0.5 * math.sin(u * 16)))
    return tris, (0.6, 0.75, 1.3), (-0.1, 0.4, -0.3), SKY_DUSK

def shot_e(t, u):  # it pecks the doormat twice, like knocking
    tris = []; porch(tris)
    shoe(tris, T(0.05, 0.32, -0.3) @ Ry(0.5), 'sandal')
    pk = 0.0
    for tp in (at(41), at(44)):
        d = t - tp
        if -0.15 < d < 0.3: pk = max(pk, math.sin(math.pi * (d + 0.15) / 0.45))
    crow(tris, T(-0.4, 0.32, -0.15) @ Ry(0.9), peck=pk)
    return tris, (-0.1, 0.62, 0.8), (-0.4, 0.45, -0.2), SKY_DUSK

def shot_f(t, u):  # Mia, deadpan: "Cool. Totally normal."
    tris = []; porch(tris)
    seated(tris, t, 'flat')
    return tris, (-0.35, 1.5, 2.9), (-0.5, 1.3, 0.9), SKY_DUSK

def walk_x(u, x0, x1, dur): return x0 + (x1 - x0) * min(1.0, u / dur)

def street(tris, t, u, mia_x, crow_x, crow_y, face='flat'):
    houses(tris)
    bob = 0.03 * abs(math.sin(u * 7))
    person(tris, T(mia_x, bob, 1.6) @ Ry(-math.pi / 2), 'mia', pose('stand', aL=0.12 + 0.3 * math.sin(u * 7), aR=0.12 - 0.3 * math.sin(u * 7)), face, t)
    crow(tris, T(crow_x, crow_y, 0.9) @ Ry(-math.pi / 2), flap=0.5 + 0.5 * math.sin(u * 14))

def shot_g(t, u):  # she follows it out to the street
    tris = []
    mx = walk_x(u, 1.6, 0.6, 1.5)
    street(tris, t, u, mx, walk_x(u, 0.2, -1.0, 1.5), 1.9, 'mad')
    return tris, (mx + 0.4, 1.4, 5.6), (mx - 0.3, 1.2, 0.8), SKY_DAY

def shot_h(t, u):  # it flies to the end of the street and lands on Walt's porch (the blue house)
    tris = []
    k = min(1.0, u / 3.0)
    cx, cy = -1.0 + (-3.2 + 1.0) * k, 1.9 - (1.9 - 0.1) * k * k
    street(tris, t, u, walk_x(u, 0.6, -1.4, 3.5), cx, cy, 'worried')
    return tris, (-0.8, 1.6, 6.6), (-1.6, 1.0, 0.0), SKY_DAY

def shot_i(t, u):  # flashback (sepia): Walt in Part 1, shrugging "nobody's missing a shoe"
    tris = []; houses(tris)
    person(tris, T(-0.85, 0, 0.3), 'dave', pose('shrug'), 'flat', t)
    person(tris, T(0.0, 0, 0.3), 'zoe', pose('shrug'), 'flat', t)
    person(tris, T(0.85, 0, 0.3), 'walt', mix(pose('stand'), pose('shrug'), u / 0.5), 'smile', t)
    return tris, (0.75, 1.5, 3.2 - 0.3 * u / 4), (0.75, 1.4, 0.2), SKY_DAY

def walt_porch(tris, t):
    porch(tris, WALT_HOUSE, WALT_DOOR)
    bowl(tris, T(0.85, 0.3, -0.45))
    sign(tris, T(1.35, 0.3, -0.55) @ Ry(-0.3))
    crow(tris, T(-1.5, 0.79, 1.05) @ Ry(0.7), peck=max(0.0, math.sin(t * 3)) ** 8)  # on the railing

def shot_j(t, u):  # Walt's porch: push in to the same red doormat
    tris = []; walt_porch(tris, t)
    k = min(1.0, u / 3.0)
    return tris, (0.2, 1.6 - 0.6 * k, 4.4 - 2.6 * k), (0, 0.5, -0.4), SKY_DAY

def shot_k(t, u):  # the bowl of peanuts and the sign
    tris = []; walt_porch(tris, t)
    return tris, (1.0 - 0.1 * u / 4, 0.95, 1.1), (1.15, 0.65, -0.5), SKY_DAY

def shot_l(t, u):  # Pepper hops down and takes a peanut
    tris = []; walt_porch(tris, t)
    pk = max(0.0, math.sin(u * 5)) ** 4
    tris = []; porch(tris, WALT_HOUSE, WALT_DOOR); bowl(tris, T(0.85, 0.3, -0.45)); sign(tris, T(1.35, 0.3, -0.55) @ Ry(-0.3))
    crow(tris, T(0.45, 0.32, -0.3) @ Ry(1.5), peck=pk)
    return tris, (0.4, 1.0, 1.9), (0.6, 0.42, -0.35), SKY_DAY

def shot_m(t, u):  # Walt opens his door and tosses Pepper a peanut
    tris = []; porch(tris, WALT_HOUSE, WALT_DOOR); bowl(tris, T(0.85, 0.3, -0.45)); sign(tris, T(1.35, 0.3, -0.55) @ Ry(-0.3))
    _, r = person(tris, T(0, 0.3, -0.75), 'walt', mix(pose('stand'), pose('hold'), u / 0.6), 'smile', t)
    if u < 1.2: peanut(tris, r @ T(0, -0.03, 0.05))
    else:
        k = min(1.0, (u - 1.2) / 0.5)
        peanut(tris, T(0.15 + 0.15 * k, 1.0 - 0.6 * k + 0.4 * math.sin(math.pi * k), -0.2 + 0.2 * k))
    crow(tris, T(0.35, 0.32, 0.05) @ Ry(math.pi + 0.4), flap=0.3 if u > 1.2 else 0.0)
    return tris, (-0.6, 1.3, 3.0), (0.1, 0.85, -0.4), SKY_DAY

def shot_n(t, u):  # Mia at the bottom of his steps, the question on her face
    tris = []; porch(tris, WALT_HOUSE, WALT_DOOR)
    person(tris, T(0.2, 0, 2.2), 'mia', pose('look_up', head=-0.15), 'shock' if u < 1.2 else 'worried', t)
    return tris, (0.35, 1.55, 3.6), (0.15, 1.3, 1.6), SKY_DAY

SHOTS = [(0.0, shot_a), (at(13) - 0.2, shot_b), (at(24) - 0.3, shot_c), (at(32) - 0.1, shot_d), (at(39) - 0.3, shot_e),
         (at(49) - 0.2, shot_f), (at(52) - 0.2, shot_g), (at(56) - 0.1, shot_h), (at(69) - 0.1, shot_i), (at(77) - 0.1, shot_j),
         (at(91) - 0.2, shot_k), (at(99) - 0.1, shot_l), (at(103) - 0.1, shot_m), (at(108) - 0.1, shot_n)]

def overlay(img, t):
    """Sepia for the Part 1 flashback."""
    if not (SHOTS[8][0] <= t < SHOTS[9][0]): return img
    a = np.asarray(img, float).mean(axis=2, keepdims=True)
    return Image.fromarray(np.clip(np.concatenate([a * 1.08 + 20, a * 0.95 + 10, a * 0.75], axis=2), 0, 255).astype(np.uint8))

if __name__ == '__main__':
    L.main(sys.modules[__name__], [0.5, 7.5, 11.5, 13.5, 16.5, 21.0, 23.5, 26.5, 30.0, 34.0, 38.5, 41.5, 45.0, 47.5])
