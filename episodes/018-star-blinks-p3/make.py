"""The Star That Knew My Name, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('s1', os.path.join(HERE, '..', '018-star-blinks-p1', 'make.py'))
s1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(s1)  # Part 1's helpers

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6  # tail: the comment prompt
CAPTION_Y = {0: 1050, 6: 1050, 7: 1050}
PART, HOOK, END_CARD, END_Y = 3, ['NOBODY CAN CLIMB', 'THAT TOWER'], 'WOULD YOU BLINK BACK?', 960
SCENES = [
    [('dramatic whisper', 'So someone in a fire tower nobody can climb was blinking my name at me.')],
    [('determined', 'At sunrise, I drove up there.')],
    [('creeped out', 'The stairs really are gone.'), ('creeped out', "Nobody's been up there in years.")],
    [('curious', "But at the bottom of the tower, there's a little brass plaque.")],
    [('gasps', '"Last lookout: Edward Hale."')],
    [('warm', 'My grandpa.'), ('warm', 'I never got to meet him.'), ('warm', 'He signed every logbook just "HALE."')],
    [('dramatic whisper', 'That night at 2:40, the star came back.')],
    [('warm', 'And it blinked three new words.'), ('warm', 'Proud of you.')],
]
ONE, TOP, BOT = s1.ONE, s1.TOP, s1.BOT
LAMP = (450, 222)        # the cabin window's middle in obs_tower_day
STAIRS = (640, 570)      # where the stairs hang broken
PLAQUE_FOCUS = (529, 1050)
POST = (445, 1140)       # foot of the tower's middle post
TOWER = (ONE, 'obs_tower_day', (450, 800))
CLOSE = (ONE, 'obs_tower_day', PLAQUE_FOCUS, None, 1.5)
RIDGE_TOP, DOME_BOT = s1.RIDGE_TOP, s1.DOME_BOT

def panels(i, t, T):
    if i in (0, 1, 2): return [TOWER]
    if i in (3, 4, 5): return [CLOSE]
    return [RIDGE_TOP, DOME_BOT]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][6][0]],
            lambda: [g[0]['words'][1][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][5][0]],
            lambda: [g[0]['words'][11][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[2]['words'][3][0]],
            lambda: [g[0]['words'][2][0], g[0]['words'][5][0]],
            lambda: [w[0] for w in g[1]['words']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 7: return [(p, 'beep') for p in pp]
    return {4: lambda: [(pp[1], 'whoosh')], 6: lambda: [(pp[1], 'beep')]}.get(i, list)()

def plaque(d, x, y, k=1.0, shown=0):
    """The little brass plaque on the tower's middle post; shown = how many of its lines are readable."""
    if k <= 0.05: return
    w, h = 190 * k, 120 * k
    rrect(d, x - w, y - h, x + w, y + h, r=14 * k, fill=(196, 150, 70), w=8 * k)
    rrect(d, x - w + 14 * k, y - h + 14 * k, x + w - 14 * k, y + h - 14 * k, r=8 * k, fill=None, outline=(150, 110, 50), w=4 * k)
    for sx in (-1, 1):
        for sy in (-1, 1): circ(d, x + sx * (w - 26 * k), y + sy * (h - 26 * k), 6 * k, fill=(150, 110, 50), outline=None, w=0)
    rows = [('LAST LOOKOUT', 38), ('EDWARD HALE', 42), ('1951 - 1989', 32)]
    for j, (tx, sz) in enumerate(rows[:shown]):
        text(d, x, y - h * 0.52 + j * h * 0.52, tx, sz * k, (70, 46, 20))

def lamp_top(d, M, t):
    """The lamp at the top of the tower, still glowing in the cabin window."""
    x, y = M(*LAMP)
    s1.glow(d, x, y, 70 + 6 * math.sin(t * 5), (255, 210, 120))
    circ(d, x, y, 12, fill=(255, 226, 140), w=4)

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the tower by day, stairs hanging broken, the lamp at the top still glowing
        M = c.MAP[0]; lamp_top(d, M, t + 0.5)
        sx, sy = M(*STAIRS)
        d.ellipse([P(sx - 120), P(sy - 130), P(sx + 120), P(sy + 130)], outline=RED, width=P(10))
        if t > pp[0]: sign(d, 540, 1470, 'NO WAY UP', min(1, pop(t, pp[0])), 54, YEL, INK)
    elif i == 1:
        # sunrise: he walks up to the tower's foot
        lamp_top(d, c.MAP[0], t)
        u = min(1, t / max(0.1, T['dur'] - 0.3)); sw = math.sin(t * 9)
        s1.hale(d, 960 - 220 * u, 1660 - 5 * abs(sw), 1.15, t, f, look=-1, la=-18 + 22 * sw, ra=18 - 22 * sw, ll=-10 * sw, rl=10 * sw)
        if t > pp[0]: sign(d, 300, 1470, 'SUNRISE', min(1, pop(t, pp[0])), 54, YEL, INK)
    elif i == 2:
        # the stairs really are gone; nobody has been up in years
        M = c.MAP[0]; lamp_top(d, M, t)
        s1.hale(d, 760, 1660, 1.15, t, f, look=-1, la=-25, ra=25)
        if t > pp[0]:
            k = min(1, pop(t, pp[0])); sx, sy = M(*STAIRS)
            d.ellipse([P(sx - 120 * k), P(sy - 130 * k), P(sx + 120 * k), P(sy + 130 * k)], outline=RED, width=P(10))
            sign(d, sx + 40, sy + 200, 'GONE', k, 50, RED, WHITE)
        if t > pp[1]: sign(d, 380, 1060, 'NOBODY IN YEARS', min(1, pop(t, pp[1])), 50, YEL, INK)
    elif i in (3, 4, 5):
        # at the foot of the middle post: the brass plaque; then the name; then grandpa and his logbook
        k = min(1, pop(t, pp[0])) if i == 3 and t > pp[0] else (0 if i == 3 else 1)
        shown = 0 if i == 3 else 3 if i == 5 else (1 if t > pp[0] else 0) + (2 if t > pp[1] else 0)
        px, py = c.MAP[0](*POST)
        line(d, [(px, py - 520), (px, py + 330)], 96, INK); line(d, [(px, py - 520), (px, py + 330)], 80, (96, 70, 50))  # the post the plaque is screwed to
        plaque(d, px, py, k, shown)
        s1.hale_close(d, ONE, 880, 940, 1.9, t, f, look=-1, la=-10, ra=-10)
        if i == 4 and t > pp[1]: starburst(d, 800, 520, min(1, pop(t, pp[1])) * 0.7, 'HALE?!')
        if i == 5:
            if t > pp[0]: sign(d, 420, 1330, 'MY GRANDPA', min(1, pop(t, pp[0])), 50, YEL, INK)
            if t > pp[1]: s1.notepad(d, 420, 600, [('LOG  1989', INK), ('2:40  ALL CLEAR', INK), ('- HALE', RED)], min(1, pop(t, pp[1])), w=440, h=290)
    else:
        # 2:40 again: the star comes back over the ridge and blinks three words; Hale at the eyepiece
        sx, sy = c.MAP[0](*s1.STAR)
        ex, ey = c.MAP[1](*s1.EYEPIECE)
        if i == 6:
            if t > pp[0]: s1.led(d, 250, 200 + 160, '2:40 AM', min(1, pop(t, pp[0])))
            if t > pp[1]: s1.star(d, sx, sy, min(1, pop(t, pp[1], 0.4)))
        else:
            s1.star(d, sx, sy, on=t < g[1]['t0'] - 0.1 or t > g[1]['t1'] + 0.1 or s1.blink_on(T, t, (1,)))
            for j, (wd, p) in enumerate(zip(('PROUD', 'OF', 'YOU'), pp)):
                if t > p: ctext(d, 540, sy + 150 + j * 115, wd, 100 * min(1, pop(t, p)), YEL, stroke=6, sc=INK)
        s1.hale(d, ex + 90, ey + 445, 1.3, t, f, look=-1, la=-75, ra=15)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .7), (2, .95), (3, .9), (4, .95), (5, .95), (6, .9), (7, .7), (7, .99)])
