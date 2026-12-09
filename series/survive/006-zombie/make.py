"""COULD YOU SURVIVE? Zombie outbreak, Part 1 of 3 (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC, HEADER = 'Could You Survive - Zombie Outbreak Part 1 (demo)', 'priya', "CDC's zombie preparedness guide", 'COULD YOU SURVIVE? PART 1'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]
KNOCKS = [at(ep, 'three', 70, 0.1), at(ep, 'slow', k=0.2), at(ep, 'knocks', 75, 0.3)]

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
    (at(ep, "don't", k=-0.1), 'tip', "DON'T RUN TO THE STORE", ['Shelves empty fast in a panic', 'Start with what you already', 'have at home'], True),
    (at(ep, 'fill', k=-0.2), 'pic', 'zombie_room', fill, None),
    (at(ep, 'you', 40, -0.1), 'tip', '1 GALLON / PERSON / DAY', ['That\'s the CDC rule for water', 'Fill pots, jugs and the tub', 'while taps still run'], False),
    (at(ep, 'then', 50, -0.2), 'tip', 'PICK 2 MEETING PLACES', ['One right outside your home', 'One outside your neighborhood', 'Everyone in the family knows both'], False),
    (at(ep, 'at', 70, -0.2), 'pic', 'zombie_room', door, (0, 10, 30, 150)),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ['WHO IS', 'AT THE DOOR?'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, 'DAY 1'), (at(ep, 'at', 70, -0.2), 'MIDNIGHT')]
if __name__ == '__main__': v.run(ep)
