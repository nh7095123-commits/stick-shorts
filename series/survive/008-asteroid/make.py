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
def relief(d, M, s, u, t, ep):  # in the basement, under the workbench, arms over her head while it shakes
    shake = math.sin(t * 45) * 6
    c.cast(d, YOU, *M(800 + shake, 820), s=s * 1.1, la=-160, ra=160, ll=-30, rl=30, look=0, face='scared', t=t)
    x0, y0 = M(560, 330); x1, _ = M(1060, 330); _, yb = M(0, 830)
    c.rrect(d, x0 + shake, y0, x1 + shake, y0 + 40, r=6, fill=(120, 80, 48), w=6)  # the sturdy table top
    for lx in (x0 + 30, x1 - 50): c.rrect(d, lx + shake, y0 + 36, lx + 20 + shake, yb, r=4, fill=(100, 66, 40), w=5)
    c.starburst(d, *M(1250, 150), 0.55 * min(1, c.pop(u, 0.4)), 'RUMBLE')

def second(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(768 + math.sin(t * 40) * 3, 800), s=s * 1.3, la=-25, ra=150, look=-1, face='scared', t=t)
    if u > 3.0:
        x, y = M(260, 150); k = min(1, c.pop(u, 3.0))
        c.circ(d, x, y, 46 * k, fill=(255, 150, 60), w=5)  # the second asteroid
        c.starburst(d, x + 40, y + 120, 0.55 * k, '#2?!')

SCENES = [
    (0.0, 'pic', 'asteroid_town', look, None),
    (at(ep, "here's", k=-0.2), 'do', 'SIRENS. RIGHT NOW.', [(at(ep, 'one'), 'Get inside, away from windows'),
        (at(ep, 'two'), 'Go to the lowest floor'), (at(ep, 'three'), 'Get under something sturdy')]),
    (at(ep, 'ground', k=-0.3), 'pic', 'basement', relief, None),
    (at(ep, 'then', k=-0.2), 'pic', 'asteroid_town', second, (60, 0, 0, 90)),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ["THERE'S A", 'SECOND ONE'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, 'RIGHT NOW')]
if __name__ == '__main__': v.run(ep)
