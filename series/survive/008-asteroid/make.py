"""COULD YOU SURVIVE? Asteroid in 72 hours, Part 1 of 3 (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC, HEADER = 'Could You Survive - Asteroid Part 1 (demo)', 'zoe', 'NASA · Ready.gov', 'COULD YOU SURVIVE? PART 1'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]

def look(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(768 + math.sin(t * 40) * 2, 800), s=s * 1.3, la=-40, ra=40, look=1, face='scared', t=t)
def bag(d, M, s, u, t, ep):
    k, sw = v.walk(u, 0.3, 3.5)
    p = c.cast(d, YOU, *M(500 + 400 * k, 800 - 40 * k), s=s * 1.3 * (1 - 0.15 * k), la=-25 - sw, ra=25 + sw, ll=-6 + sw, rl=6 - sw, look=1, face='flat', t=t)
    hx, hy = p['head']
    c.rrect(d, hx - 60 * s, hy + 90 * s, hx - 18 * s, hy + 190 * s, r=10, fill=(60, 110, 70), w=4)  # go-bag on her back
def relief(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(768, 800), s=s * 1.3, la=-130, ra=130, look=1, face='big', t=t)
    if u > 2.4: c.starburst(d, *M(1100, 200), 0.6 * min(1, c.pop(u, 2.4)), 'BOOM!')
def second(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(768 + math.sin(t * 40) * 3, 800), s=s * 1.3, la=-25, ra=150, look=-1, face='scared', t=t)
    if u > 3.0:
        x, y = M(260, 150); k = min(1, c.pop(u, 3.0))
        c.circ(d, x, y, 46 * k, fill=(255, 150, 60), w=5)  # the second asteroid
        c.starburst(d, x + 40, y + 120, 0.55 * k, '#2?!')

SCENES = [
    (0.0, 'pic', 'asteroid_town', look, None),
    (at(ep, 'in', 22, -0.2), 'tip', 'TRUE STORY: 2022', ["NASA's DART spacecraft hit", 'an asteroid on purpose', 'and changed its orbit'], False),
    (at(ep, 'so', 45, -0.2), 'pic', 'asteroid_town', bag, None),
    (at(ep, 'hour', k=-0.2), 'pic', 'asteroid_town', relief, (40, 0, 60, 70)),
    (at(ep, 'then', 75, -0.2), 'pic', 'asteroid_town', second, (60, 0, 0, 90)),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ["THERE'S A", 'SECOND ONE'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, '72 HOURS LEFT'), (at(ep, 'hour', k=-0.2), 'HOUR 70')]
if __name__ == '__main__': v.run(ep)
