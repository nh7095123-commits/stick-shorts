"""The Kid in the Window, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, sign, starburst, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, folder):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, '..', folder, 'make.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
p1, p2 = _load('p1', '013-kid-in-window-p1'), _load('p2', '013-kid-in-window-p2')  # the boy's window; the drawing, clipping

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6  # tail: the comment prompt
CAPTION_Y = {0: 1050, 1: 1050, 2: 1050, 5: 1050}
PART, HOOK, END_CARD, END_Y = 3, ["HE WASN'T", 'WAVING ANYMORE'], 'WHAT WAS IN THE CLOSET?', 950
SCENES = [
    [('dramatic whisper', 'So the boy in the empty house across the street had drawn me in my window, with someone standing behind me.')],
    [('scared', 'That night, at 11, he was there again.')],
    [('dramatic whisper', "But he wasn't waving."), ('dramatic whisper', 'He was pointing.'), ('dramatic whisper', 'Behind me.')],
    [('gasps', 'I turned around.'), ('gasps', 'My closet door was open.'), ('gasps', 'I always keep it closed.')],
    [('nervous', "I didn't look inside.")],
    [('scared', 'When I looked back at the window, the boy was smiling.'), ('dramatic whisper', 'And he waved goodbye.')],
]
ONE, TOP, BOT = p1.ONE, p1.TOP, p1.BOT
NIGHT = p1.NIGHT
CLOSET = [(950, 131), (1022, 100), (1022, 1088), (950, 1062)]  # the left closet door in mia_room_night, background coordinates

def panels(i, t, T):
    room = (BOT, 'mia_room_night', (360, 760), NIGHT)
    if i == 0: return [(TOP, 'old_house_night', (437, 540), None, 2.6), (BOT, 'boy_room_day', (470, 520), None, 1.3)]
    if i == 2: return [(TOP, 'old_house_night', (437, 500), None, 2.6), room]
    if i in (1, 5): return [(TOP, 'old_house_night', (437, 590), None, 1.7), room]
    if i == 3: return [(ONE, 'mia_room_night', (700, 900), NIGHT)]
    return [(ONE, 'mia_room_night', (990, 600), NIGHT, 2.0)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][11][0]],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[1]['words'][2][0], g[2]['words'][0][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][4][0], g[2]['words'][4][0]],
            lambda: [],
            lambda: [g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'creak')], 3: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

def closet(d, M, box, k=1.0):
    """Mia's left closet door swung open into the room, the inside pitch dark. k: 0 closed .. 1 open."""
    if k <= 0.02: return
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = [M(x, y) for x, y in CLOSET]
    w = bx - ax
    def body(ld):
        c.poly(ld, [(ax, ay), (ax + w * min(1, k * 1.4), by + (ay - by) * (1 - min(1, k * 1.4))), (ax + w * min(1, k * 1.4), cy), (dx, dy)], (8, 8, 12), 4)
        sw = w * 1.3 * k  # the door itself, its free edge swinging toward us
        c.poly(ld, [(ax, ay), (ax - sw, ay - w * 0.4 * k), (ax - sw, dy + w * 0.55 * k), (dx, dy)], (150, 152, 170), 5)
        c.circ(ld, ax - sw * 0.85, (ay + dy) / 2, max(4, w * 0.06), fill=(60, 50, 44), outline=None, w=0)  # knob
    p2.clipped(d, box, body)

def mia_window(d, t, f, pj=True, la=-30, ra=10, look=-1):
    return c.cast(d, 'mia', 380, 1800, s=0.95, look=look, face=f, t=t, pj=pj, la=la, ra=ra)

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the boy in his lit window, not waving, pointing; below, his crayon drawing with the dark someone behind her
        p1.window(d, c.MAP[0], t + 0.5, wave='point', face='flat')
        p2.drawing(d, 540, 1480, 0.68, t, figure=1.0)
        if t > pp[0]: starburst(d, 860, 1330, min(1, pop(t, pp[0])) * 0.55, 'ME')
    elif i == 1:
        # 11 PM: his lamp, he stands there, not waving; Mia at her window
        p1.window(d, c.MAP[0], t, wave=None, face='flat')
        p1.clock(d, 860, 560, min(1, pop(t, pp[0])) if t > pp[0] else 0)
        mia_window(d, t, f, la=-20, ra=10)
    elif i == 2:
        # he lifts his arm: pointing. Behind her, very slowly, the closet door swings open
        p1.window(d, c.MAP[0], t, wave='point' if t > pp[0] else None, face='flat')
        p1.clock(d, 860, 560)
        if t > pp[1]: closet(d, c.MAP[1], BOT, min(1, (t - pp[1]) / 1.4))
        mia_window(d, t, f, la=-10, ra=-10)
        if t > pp[1]: sign(d, 600, 1260, 'BEHIND ME', min(1, pop(t, pp[1])), 54, RED, WHITE)
    elif i == 3:
        # she turns: the closet door is open, dark inside
        closet(d, c.MAP[0], ONE)
        turned = t > pp[0]
        c.cast(d, 'mia', 380, 1800, s=1.25, look=1 if turned else -1, face=f, t=t, pj=True, la=-20, ra=20 if not turned else -60)
        if t > pp[1]: starburst(d, 640, 560, min(1, pop(t, pp[1])) * 0.7, 'OPEN')
        if t > pp[2]: sign(d, 560, 420, 'ALWAYS CLOSED', min(1, pop(t, pp[2])), 52, YEL, INK)
    elif i == 4:
        # she won't look: close on her, eyes away from the dark doorway
        closet(d, c.MAP[0], ONE)
        p2.clipped(d, ONE, lambda ld: c.cast(ld, 'mia', 360, 980 + 335 * 2.3, s=2.3, look=-1, face=f, t=t, pj=True, la=-10, ra=-30))
    else:
        # back to the window: he smiles, waves goodbye, and his lamp goes out. Behind Mia the closet stays open
        out = t > g[1]['t1'] + 0.15
        p1.window(d, c.MAP[0], t, lit=not out, wave='wave' if t > pp[0] else None, face='smile')
        p1.clock(d, 860, 560)
        closet(d, c.MAP[1], BOT)
        mia_window(d, t, f, la=-30, ra=10)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .8), (1, .8), (2, .4), (2, .99), (3, .5), (3, .95), (4, .6), (5, .5), (5, .99)])
