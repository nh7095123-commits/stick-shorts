"""COULD YOU SURVIVE? Broken down in the desert, one short episode (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC = 'Could You Survive - Desert Breakdown (demo)', 'mia', 'Phoenix Fire Dept · NPS'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]

def stuck(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(660, 640), s=s * 1.3, la=-20, ra=150, look=-1, face='worried', t=t)  # shading her eyes
def go(d, M, s, u, t, ep):
    k, sw = v.walk(u, 0.4, 2.8)
    c.cast(d, YOU, *M(660 + 260 * k, 640 - 60 * k), s=s * 1.3 * (1 - 0.2 * k), la=-25 - sw, ra=25 + sw, ll=-6 + sw, rl=6 - sw, look=1, face='flat', t=t)
def shade(d, M, s, u, t, ep):
    p = c.cast(d, YOU, *M(380, 650), s=s * 1.3, la=-20, ra=150 if int(u) % 3 == 0 else 70, look=1, face='smile', t=t)
    c.rrect(d, p['rh'][0] - 9, p['rh'][1] - 34, p['rh'][0] + 9, p['rh'][1] + 4, r=4, fill=(90, 160, 230), w=4)  # water bottle
def mom(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(560, 650), s=s * 1.3, la=-20, ra=130 if u > 2.2 else 20, look=1, face='big' if u > 2.2 else 'o', t=t)
    k, sw = v.walk(u, 0.6, 2.6)
    c.cast(d, 'rose', *M(1300 - 420 * k, 660), s=s * 1.3, la=-20 - sw, ra=20 + sw if k < 1 else 120, ll=-6 + sw, rl=6 - sw, look=-1, face='smile', t=t)
    if u > 2.6: c.starburst(d, *M(900, 300), 0.6 * min(1, c.pop(u, 2.6)), 'MOM?!')

SCENES = [
    (0.0, 'pic', 'desert_car', stuck, None),
    (at(ep, 'your', 5, -0.3), 'pic', 'desert_car', go, None),
    (at(ep, "don't", k=-0.1), 'tip', 'STAY WITH YOUR CAR', ['A car is far easier to spot', 'from the air than a person,', "and it's your shade"], False),
    (at(ep, 'and', 45, -0.2), 'tip', "DON'T RATION WATER", ["In this heat, if you're thirsty,", 'drink. Loose clothes slow sweat', 'so it cools you longer'], True),
    (at(ep, 'keep', 55, -0.2), 'pic', 'desert_car', shade, None),
    (at(ep, '40', k=-0.2), 'pic', 'desert_car', mom, None),
    (at(ep, 'would', k=-0.2), 'end', ['WOULD YOU', 'HAVE SURVIVED?'], 'FOLLOW FOR MORE'),
]
BADGES = [(0.0, '110°F'), (at(ep, '40', k=-0.2), '+40 MIN')]
if __name__ == '__main__': v.run(ep)
