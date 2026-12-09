"""COULD YOU SURVIVE? Lost at sunset, Part 1 of 3 (demo). Usage: make.py preview | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import survive as v
from survive import c, at, P
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE, YOU, SRC, HEADER = 'Could You Survive - Lost at Sunset Part 1 (demo)', 'mia', 'US Forest Service · NPS', 'COULD YOU SURVIVE? PART 1'
v.load(sys.modules[__name__]); ep = sys.modules[__name__]
NIGHT = (0, 0, 40, 150)

def lost(d, M, s, u, t, ep):
    k, sw = v.walk(u, 0.3, 5.5)
    c.cast(d, YOU, *M(380 + 420 * k, 700), s=s * 1.3, la=-25 - sw, ra=25 + sw, ll=-6 + sw, rl=6 - sw, look=1 if k < 1 else (-1 if int(u) % 2 else 1), face='worried', t=t)
def whistle(d, M, s, u, t, ep):
    p = c.cast(d, YOU, *M(1180, 720), s=s * 1.3, la=-20, ra=160, look=-1, face='flat', t=t)
    for j in range(3):  # her three blasts
        if 2.6 + j * 0.5 < u < 3.0 + j * 0.5: c.starburst(d, p['head'][0] - 140 - j * 70, p['head'][1] - 120 - j * 40, 0.55, 'TWEET!')
def answer(d, M, s, u, t, ep):
    c.cast(d, YOU, *M(1180 + math.sin(t * 40) * 3, 720), s=s * 1.3, la=-40, ra=40, look=-1, face='scared' if u > 2.6 else 'worried', t=t)
    for j in range(3):  # three whistles back, from the dark trees
        if u > 2.7 + j * 0.35: c.starburst(d, *M(420 + j * 120, 330 - j * 30), 0.5 * min(1, c.pop(u, 2.7 + j * 0.35)), 'TWEET')

SCENES = [
    (0.0, 'pic', 'forest_sunset', lost, None),
    (at(ep, "don't", k=-0.1), 'tip', 'LOST? STAY PUT', ['Searchers start where', 'you were last seen', 'Walking takes you further away'], False),
    (at(ep, 'so', k=-0.2), 'pic', 'forest_sunset', whistle, (0, 0, 40, 90)),
    (at(ep, 'three', 57, -0.1), 'tip', '3 BLASTS = HELP', ['Three whistles, flashes or shouts', 'is the universal distress call', 'A whistle saves your voice'], False),
    (at(ep, 'then', k=-0.2), 'pic', 'forest_sunset', answer, NIGHT),
    (ep.WORDS[-1][2] / 1000 + 0.3, 'end', ['WHO BLEW', 'THE WHISTLE?'], 'FOLLOW FOR PART 2'),
]
BADGES = [(0.0, 'HOUR 1'), (at(ep, 'then', k=-0.2), 'NIGHT')]
if __name__ == '__main__': v.run(ep)
