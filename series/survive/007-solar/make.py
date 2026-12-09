"""COULD YOU SURVIVE? Solar superstorm, one short episode (demo, male narrator). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC = 'Could You Survive - Solar Superstorm (demo)', 'dave', 'Carrington Event records · CDC kit list'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]

def sky(d, M, s, u, t, ep):
    p = c.cast(d, YOU, *M(560, 790), s=s * 1.4, la=-20, ra=20, look=1, face='o', t=t)
    if u > 2.0 and int(u * 6) % 2: c.starburst(d, *M(1440, 180), 0.55, 'ZZT!')  # the sparking line
def kit(d, M, s, u, t, ep):
    p = c.cast(d, YOU, *M(560, 790), s=s * 1.4, la=-20, ra=100, look=1, face='flat', t=t)
    c.rrect(d, p['rh'][0] - 30, p['rh'][1] - 24, p['rh'][0] + 30, p['rh'][1] + 14, r=8, fill=(214, 60, 50), w=4)  # the crank radio
    c.circ(d, p['rh'][0] - 12, p['rh'][1] - 5, 9, fill=(60, 60, 70), w=3)
def neighbor(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(600, 790), s=s * 1.4, la=-20, ra=20, look=-1, face='o' if u < 4.5 else 'smug', t=t)
    if u > 4.5:
        k, sw = v.walk(u, 4.5, 6.3)
        p = c.cast(d, 'walt', *M(80 + 240 * k, 800), s=s * 1.4, la=-20 - sw, ra=120, ll=-6 + sw, rl=6 - sw, look=1, face='smug', t=t)
        c.sign(d, p['head'][0], p['top'] - 50, 'CHARGING $5', 0.5, 40, c.YEL, c.INK)  # above his own head, clear of Dave's face

SCENES = [
    (0.0, 'pic', 'solar_city', sky, None),
    (at(ep, "here's", k=-0.2), 'do', 'THE GRID IS DOWN', [(at(ep, 'one'), 'Unplug everything'),
        (at(ep, 'two'), 'Grab cash'), (at(ep, 'three'), 'Fill every jug with water')]),
    (at(ep, 'then', k=-0.2), 'pic', 'solar_city', neighbor, None),
    (at(ep, 'would', k=-0.2), 'end', ['WOULD YOU', 'HAVE SURVIVED?'], 'FOLLOW FOR MORE'),
]
BADGES = [(0.0, 'RIGHT NOW')]
if __name__ == '__main__': v.run(ep)
