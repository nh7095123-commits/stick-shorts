"""COULD YOU SURVIVE? City-wide blackout in a heatwave, one short episode (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC = 'Could You Survive - Blackout (demo)', 'zoe', 'USDA · FoodSafety.gov'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]

def note(d, M, k):
    if k <= 0.05: return
    x, y = M(1040, 330)
    c.rrect(d, x - 60 * k, y - 45 * k, x + 60 * k, y + 45 * k, r=4, fill=(255, 236, 120), w=4)
    c.ctext(d, x, y - 12 * k, 'DO NOT', 22 * k, c.RED); c.ctext(d, x, y + 16 * k, 'OPEN', 22 * k, c.RED)
def hot(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(720, 800), s=s * 1.4, la=-20, ra=20, look=1, face='worried', t=t)
    if u > 1.5: c.starburst(d, *M(420, 250), 0.6 * min(1, c.pop(u, 1.5)), 'HOT!')
def reach(d, M, s, u, t, ep):
    k, sw = v.walk(u, 0.2, 2.2)
    c.cast(d, YOU, *M(720 + 220 * k, 800), s=s * 1.4, la=-20 - sw, ra=20 + sw + 60 * (k == 1), ll=-6 + sw, rl=6 - sw, look=1, face='smile', t=t)
def tape(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(930, 800), s=s * 1.4, la=-20, ra=120 if u < 5.5 else 20, look=1, face='smug', t=t)
    note(d, M, min(1, c.pop(u, 4.0)))
def empty(d, M, s, u, t, ep):
    x0, y0 = M(1000, 70); x1, y1 = M(1270, 630)
    if u > 2.9:  # the fridge door swings open: nothing inside
        d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(240, 244, 250), outline=c.INK, width=P(6))
        for yy in (0.3, 0.55, 0.8): c.line(d, [(x0 + 10, y0 + (y1 - y0) * yy), (x1 - 10, y0 + (y1 - y0) * yy)], 5, (170, 180, 190))
    else: note(d, M, 1)
    c.cast(d, YOU, *M(880, 800), s=s * 1.4, la=-20, ra=90 if u > 2.9 else 20, look=1, face='o' if u > 4.5 else 'smile', t=t)
    if u > 4.5: c.starburst(d, *M(1140, 330), 0.7 * min(1, c.pop(u, 4.5)), 'EMPTY?!')
    if u > 5.8:  # the roommate wanders in, chewing
        k, sw = v.walk(u, 5.8, 7.6)
        p = c.cast(d, 'dave', *M(150 + 300 * k, 800), s=s * 1.4, la=-20 - sw, ra=110, ll=-6 + sw, rl=6 - sw, look=1, face='smug', t=t)
        c.circ(d, p['rh'][0], p['rh'][1] - 6, 16 * s * 1.4, fill=(214, 150, 80), w=4)

SCENES = [
    (0.0, 'pic', 'kitchen_blackout', hot, None),
    (at(ep, 'your', k=-0.3), 'pic', 'kitchen_blackout', reach, None),
    (at(ep, "don't", k=-0.1), 'tip', 'KEEP IT CLOSED', ['Fridge: food safe about 4 hours', 'Full freezer: about 48 hours', 'Half-full freezer: about 24'], False),
    (at(ep, 'every', k=-0.3), 'pic', 'kitchen_blackout', tape, None),
    (at(ep, '4', 60, -0.2), 'pic', 'kitchen_blackout', empty, (255, 230, 160, 35)),
    (at(ep, 'would', k=-0.2), 'end', ['WOULD YOU', 'HAVE SURVIVED?'], 'FOLLOW FOR MORE'),
]
BADGES = [(0.0, '10 PM'), (at(ep, '4', 60, -0.2), '2 AM')]
if __name__ == '__main__': v.run(ep)
