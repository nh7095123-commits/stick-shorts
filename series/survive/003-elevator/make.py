"""COULD YOU SURVIVE? Stuck in an elevator, Part 1 of 3 (demo, male narrator). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC, HEADER = 'Could You Survive - Stuck in an Elevator Part 1 (demo)', 'marcus', 'building safety guides', 'COULD YOU SURVIVE? PART 1'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]

def dark(d, a):
    d.rectangle([0, 0, P(v.W), P(v.PH)], fill=(0, 0, 10, int(a)))
def stop(d, M, s, u, t, ep):
    shake = math.sin(t * 50) * 10 if 0.4 < u < 1.4 else 0
    c.cast(d, YOU, *M(700 + shake, 830), s=s * 1.5, la=-30, ra=30, look=0, face='o' if u > 0.5 else 'smile', t=t)
    if 1.3 < u < 3.0 and int(u * 12) % 3 == 0: dark(d, 170)  # the lights flicker
def pry(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(760, 830), s=s * 1.5, la=-95, ra=95, look=0, face='worried', t=t)
def alarm(d, M, s, u, t, ep):
    p = c.cast(d, YOU, *M(940, 830), s=s * 1.5, la=-20, ra=115, look=1, face='flat', t=t)
    if u > 0.4: c.starburst(d, *M(1250, 380), 0.6 * min(1, c.pop(u, 0.4)), 'RING!')
def speaker(d, M, s, u, t, ep):
    x, y = M(1093, 215)
    if int(u * 4) % 2 == 0: c.circ(d, x, y, 60 * s * 2, fill=(255, 230, 120, 90), outline=None, w=0)
    c.cast(d, YOU, *M(900, 830), s=s * 1.5, la=-20, ra=20, look=1, face='smile', t=t)
def strange(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(760 + math.sin(t * 40) * 3, 830), s=s * 1.5, la=-40, ra=40, look=1, face='scared' if u > 2.5 else 'worried', t=t)
    if u > 2.8: c.starburst(d, *M(1093, 215), 0.7 * min(1, c.pop(u, 2.8)), '14?!')

SCENES = [
    (0.0, 'pic', 'elevator', stop, None),
    (at(ep, 'your', k=-0.3), 'pic', 'elevator', pry, None),
    (at(ep, "don't", k=-0.1), 'tip', 'NEVER CLIMB OUT', ["Don't force the doors open:", 'the car can move without warning', "And you won't run out of air"], True),
    (at(ep, 'press', k=-0.2), 'pic', 'elevator', alarm, None),
    (at(ep, 'the', 50, -0.2), 'pic', 'elevator', speaker, None),
    (at(ep, "that's", k=-0.5), 'pic', 'elevator', strange, (60, 0, 0, 110)),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ['FLOOR 14?'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, 'FLOOR 9'), (at(ep, '14'), 'FLOOR 14?')]
if __name__ == '__main__': v.run(ep)
