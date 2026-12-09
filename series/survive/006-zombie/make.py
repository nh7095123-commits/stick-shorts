"""COULD YOU SURVIVE? Zombie outbreak, Part 1 of 3 (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC, HEADER = 'Could You Survive - Zombie Outbreak Part 1 (demo)', 'priya', "CDC's zombie preparedness guide", 'COULD YOU SURVIVE? PART 1'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]
KNOCKS = [at(ep, 'three', 45, 0.1), at(ep, 'slow', k=0.2), at(ep, 'knocks', k=0.3)]

def window(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(900, 760), s=s * 1.3, la=-20, ra=20, look=1, face='worried', t=t)
def fill(d, M, s, u, t, ep):
    k, sw = v.walk(u, 0.2, 1.6)
    p = c.cast(d, YOU, *M(900 + 250 * k, 780), s=s * 1.3, la=-20 - sw, ra=20 + sw if k < 1 else 70, ll=-6 + sw, rl=6 - sw, look=1, face='flat', t=t)
    if k == 1: c.rrect(d, p['rh'][0] - 14, p['rh'][1] - 40, p['rh'][0] + 14, p['rh'][1] + 6, r=6, fill=(120, 180, 240), w=4)  # a water jug
def door(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(760 + math.sin(t * 40) * 3, 780), s=s * 1.3, la=-40, ra=40, look=-1, face='scared', t=t)
    for j, tk in enumerate(KNOCKS):
        if t > tk: c.starburst(d, *M(200, 180 + j * 120), 0.5 * min(1, c.pop(t, tk)), 'KNOCK')

SCENES = [
    (0.0, 'pic', 'zombie_room', window, None),
    (at(ep, "here's", k=-0.2), 'do', "IT'S HAPPENING", [(at(ep, 'one'), 'Lock doors, close curtains'),
        (at(ep, 'two'), 'Fill the tub with water'), (at(ep, 'three'), 'Text family a meeting spot')]),
    (at(ep, 'then', k=-0.2), 'pic', 'zombie_room', door, (0, 10, 30, 150)),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ['WHO IS', 'AT THE DOOR?'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, 'RIGHT NOW'), (at(ep, 'then', k=-0.2), 'MIDNIGHT')]
if __name__ == '__main__': v.run(ep)
