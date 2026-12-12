"""The Star That Knew My Name, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('s1', os.path.join(HERE, '..', '018-star-blinks-p1', 'make.py'))
s1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(s1)  # Part 1's helpers

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1050, 2: 1050, 3: 1500, 4: 1050, 5: 1050}
PART, HOOK, END_CARD, END_Y = 2, ["IT WASN'T", 'A STAR'], 'FOLLOW FOR PART 3', 1010
SCENES = [
    [('nervous', 'So a star over the next ridge blinked my name in Morse code at 2:40 AM.')],
    [('determined', 'Tonight, I pointed the big telescope at it.')],
    [('creeped out', "It's not a star."), ('creeped out', "It's a lamp."), ('creeped out', 'In the old fire lookout tower on the next mountain.')],
    [('dramatic whisper', 'That tower has been closed for thirty years.'), ('dramatic whisper', 'The stairs fell in.')],
    [('scared', 'Through the telescope, I could see the lamp swinging.')],
    [('gasps', 'And someone holding it, raising a telescope of their own, pointed right at me.')],
]
ONE, TOP, BOT = s1.ONE, s1.TOP, s1.BOT
NIGHT = (8, 12, 40, 175)   # turns obs_tower_day into night
WIN = (300, 190, 600, 255)  # the tower cabin's window band in obs_tower_day
STAIRS = (640, 570)         # where the stairs hang broken
SCOPE_C, SCOPE_R = (540, 500), 420
CABIN = (TOP, 'speed', (12, 14, 28), (16, 18, 34))
WINS = (280, 330, 800, 690)  # the cabin window as drawn inside the telescope view (screen coordinates)
DOME_BOT = (BOT, 'obs_dome_night', (800, 850), None, 1.3)

def panels(i, t, T):
    g = T['segs']
    if i == 0: return [CABIN, DOME_BOT]
    if i == 1: return [(ONE, 'obs_dome_night', (500, 900))]
    if i == 2:
        pp = pops(i, T)
        if t < pp[1]: return [(TOP, 'speed', (4, 4, 8), (6, 6, 12)), DOME_BOT]
        if t < pp[2]: return [CABIN, DOME_BOT]
        return [(TOP, 'obs_tower_day', (450, 520), NIGHT, 1.25), DOME_BOT]
    if i == 3: return [(ONE, 'obs_tower_day', (450, 650), NIGHT, 1.15)]
    return [CABIN, DOME_BOT]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][7][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][5][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][2][0], g[2]['words'][5][0]],
            lambda: [g[0]['words'][6][0], g[1]['words'][1][0]],
            lambda: [g[0]['words'][8][0]],
            lambda: [g[0]['words'][1][0], g[0]['words'][4][0], g[0]['words'][12][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'whoosh')], 5: lambda: [(pp[2], 'whoosh')]}.get(i, list)()

def lantern(d, x, y, s=1.0, lit=True, glow=True):
    """An old fire-watch lantern: wire handle, glowing glass, dark cap and base."""
    if lit and glow: s1.glow(d, x, y, 70 * s, (255, 200, 110))
    d.arc([P(x - 26 * s), P(y - 72 * s), P(x + 26 * s), P(y - 22 * s)], 180, 360, fill=INK, width=P(6 * s))
    rrect(d, x - 30 * s, y - 40 * s, x + 30 * s, y - 28 * s, r=4 * s, fill=(40, 40, 46), w=4 * s)
    rrect(d, x - 24 * s, y - 28 * s, x + 24 * s, y + 28 * s, r=10 * s, fill=(255, 220, 120) if lit else (80, 80, 90), w=5 * s)
    rrect(d, x - 30 * s, y + 28 * s, x + 30 * s, y + 40 * s, r=4 * s, fill=(40, 40, 46), w=4 * s)

def win_box(M):
    x0, y0 = M(WIN[0], WIN[1]); x1, y1 = M(WIN[2], WIN[3]); return (x0, y0, x1, y1)

def cabin(d, lit=True):
    """Close through the telescope: the tower cabin's plank wall and its window, lit warm from inside (or dark)."""
    x0, y0, x1, y1 = WINS
    d.rectangle([P(60), P(y0 - 150), P(1020), P(y1 + 170)], fill=(58, 44, 38))
    for j in range(9): line(d, [(60, y0 - 150 + j * 60), (1020, y0 - 150 + j * 60)], 4, (40, 30, 26))
    c.poly(d, [(40, y0 - 150), (540, y0 - 270), (1040, y0 - 150)], (34, 30, 34), 6)  # roof edge
    inner = (255, 186, 96) if lit else (20, 24, 40)
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=inner)
    if lit:
        for j in range(5):
            r = 200 - j * 34; col = tuple(int(a + (b - a) * j / 4) for a, b in zip((255, 186, 96), (255, 236, 170)))
            d.ellipse([P(540 - r * 1.3), P(520 - r), P(540 + r * 1.3), P(520 + r)], fill=col)
    rrect(d, x0 - 14, y0 - 14, x1 + 14, y1 + 14, r=4, fill=None, outline=(30, 24, 22), w=22)
    rrect(d, x0 - 30, y1 + 10, x1 + 30, y1 + 40, r=4, fill=(90, 70, 58), w=6)  # sill

def muntins(d):
    x0, y0, x1, y1 = WINS
    line(d, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 12, (30, 24, 22))
    line(d, [(x0, (y0 + y1) / 2 - 40), (x1, (y0 + y1) / 2 - 40)], 12, (30, 24, 22))

def figure(d, t, raise_k=1.0):
    """The someone in the window: a solid dark silhouette from the chest up, against the lamp light, a lantern in one hand, a small telescope rising to his eye."""
    p = s1.silhouette(d, 590, 470 + 335 * 0.95, 0.95, t, la=-40, ra=-30 - 70 * raise_k, box=WINS, scope_raise=raise_k)
    lx, ly = p['lh']
    s1.clipped(d, WINS, lambda ld: lantern(ld, lx - 10, ly + 26, 1.0, glow=False))
    muntins(d)
    return p

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    ex, ey = (s1.c.MAP[1](*s1.EYEPIECE) if len(c.MAP) > 1 else (0, 0))
    def hale_at_scope(lean=0):
        s1.hale(d, ex + 90, ey + 445, 1.3, t, f, look=-1, lean=lean, la=-75, ra=15)
    if i == 0:
        # sound-off hook: through the telescope, a figure in the tower window holding a lamp, a telescope aimed straight at us
        cabin(d); figure(d, t + 0.5)
        s1.scope(d, TOP, *SCOPE_C, SCOPE_R)
        hale_at_scope(lean=12 * max(0, 1 - t / 0.6))
        if t > pp[0]: s1.morse(d, 540, 960 - 20, '.... .- .-.. .', size=22)
    elif i == 1:
        # tonight: he swings the big telescope to the ridge
        x, y = c.MAP[0](*s1.EYEPIECE)
        s1.hale(d, x + 80, y + 445, 1.3, t, f, look=-1, la=-75, ra=-20)
        if t > pp[0]: sign(d, 300, 420, 'TONIGHT', min(1, pop(t, pp[0])), 54, YEL, INK)
        if t > pp[1]: starburst(d, 540, 640, min(1, pop(t, pp[1])) * 0.7, 'ZOOM')
    elif i == 2:
        # not a star: a glare first, then a lamp, then the old fire tower around it
        if t < pp[1]:
            s1.star(d, 540, 500, size=1.8)
        elif t < pp[2]:
            cabin(d, lit=False); s1.clipped(d, WINS, lambda ld: lantern(ld, 540, 520, 1.8, glow=False)); muntins(d)
        else:
            x0, y0, x1, y1 = win_box(c.MAP[0]); s1.glow(d, (x0 + x1) / 2, (y0 + y1) / 2, 70)
            circ(d, (x0 + x1) / 2, (y0 + y1) / 2, 9, fill=(255, 220, 120), w=3)
        s1.scope(d, TOP, *SCOPE_C, SCOPE_R)
        if t > pp[0] and t < pp[1]: sign(d, 540, 960 - 30, 'NOT A STAR', min(1, pop(t, pp[0])), 50, RED, WHITE)
        if t > pp[2]: sign(d, 540, 960 - 30, 'OLD FIRE TOWER', min(1, pop(t, pp[2])), 50, YEL, INK)
        hale_at_scope()
    elif i == 3:
        # the tower: closed thirty years, stairs fallen in; the lamp still lit at the top
        M = c.MAP[0]; x0, y0, x1, y1 = win_box(M)
        s1.glow(d, (x0 + x1) / 2, (y0 + y1) / 2, 60); circ(d, (x0 + x1) / 2, (y0 + y1) / 2, 8, fill=(255, 220, 120), w=3)
        if t > pp[0]: sign(d, 540, 1040, 'CLOSED 30 YEARS', min(1, pop(t, pp[0])), 54, RED, WHITE)
        if t > pp[1]:
            k = min(1, pop(t, pp[1])); sx, sy = M(*STAIRS)
            d.ellipse([P(sx - 120 * k), P(sy - 130 * k), P(sx + 120 * k), P(sy + 130 * k)], outline=RED, width=P(10))
            sign(d, sx, sy + 190, 'NO STAIRS', k, 46, YEL, INK)
    elif i == 4:
        # through the telescope: the lamp, swinging in the window, held by... (nobody visible yet)
        cabin(d, lit=False); x0, y0, x1, y1 = WINS
        a = math.sin(t * 2.6) * 0.45 if t > pp[0] - 0.4 else 0.0
        px, py = (x0 + x1) / 2 - 120, y0 - 10; L = 190
        lx, ly = px + L * math.sin(a), py + L * math.cos(a)
        s1.clipped(d, (x0, y0, x1, y1), lambda ld: (line(ld, [(px, py), (lx, ly - 70)], 5), lantern(ld, lx, ly, 1.6, glow=False)))
        muntins(d)
        s1.scope(d, TOP, *SCOPE_C, SCOPE_R)
        hale_at_scope()
    else:
        # someone is holding it; he raises his own telescope, pointed right at us. Hale jerks back
        k = min(1, (t - pp[1]) / 0.9) if t > pp[1] else 0
        cabin(d); figure(d, t, raise_k=k)
        s1.scope(d, TOP, *SCOPE_C, SCOPE_R)
        back = max(0, min(1, (t - pp[2]) / 0.3)) if t > pp[2] else 0
        s1.hale(d, ex + 90, ey + 445, 1.3, t, 'o' if back else f, look=-1, lean=16 * back, la=-75 + 60 * back, ra=15 + 25 * back)
        if t > pp[2]: starburst(d, 300, 1400, min(1, pop(t, pp[2])) * 0.6, 'ME?!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .8), (1, .9), (2, .2), (2, .5), (2, .95), (3, .95), (4, .7), (5, .5), (5, .99)])
