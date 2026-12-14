"""The Extra Floor, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['THERE IS NO', '13TH FLOOR'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('nervous', 'I work late in a twelve story office building.'), ('nervous', 'Same elevator.'), ('nervous', 'Every night.')],
    [('creeped out', 'Tonight, the elevator had a new button.'), ('creeped out', 'Thirteen.')],
    [('serious', 'There is no thirteenth floor.'), ('serious', "I've worked here six years.")],
    [('nervous', "I didn't press it."), ('nervous', 'I pressed lobby.')],
    [('scared', 'The elevator went up.')],
    [('whispering', 'The floor numbers kept climbing.'), ('whispering', 'Ten.'), ('whispering', 'Eleven.'), ('whispering', 'Twelve.')],
    [('gasps', 'Thirteen.'), ('gasps', 'And the doors started to open.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (8, 12, 40, 150)
STEEL, STEEL2, STEEL3, LED, VOID = (150, 156, 166), (176, 182, 192), (120, 126, 136), (255, 50, 40), (20, 40, 36)

def panels(i, t, T):
    if i == 0: return [(ONE, 'office', (540, 900), NIGHT)]
    if i in (1, 3): return [(ONE, 'speed', (90, 94, 102), (110, 114, 122))]
    if i == 5: return [(ONE, 'speed', (14, 14, 18), (24, 24, 30))]
    if i == 6: return [(TOP, 'speed', (14, 14, 18), (24, 24, 30)), (BOT, 'speed', STEEL3, STEEL)]
    return [(ONE, 'speed', STEEL3, STEEL)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][5][0], g[1]['t0']],
            lambda: [g[1]['t0']],
            lambda: [g[0]['words'][2][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[1]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[0]['t0'], g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'beep')], 3: lambda: [(pp[1], 'beep')], 4: lambda: [(pp[0], 'whoosh')],
            5: lambda: [(p, 'beep') for p in pp], 6: lambda: [(pp[0], 'beep'), (pp[1], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def buttons(d, x, y, t, lit=(), k13=0.0, s=1.0):
    """The elevator's button panel: L and 1-12 in two columns; a 13th button can appear at the top."""
    rrect(d, x - 170 * s, y - 760 * s, x + 170 * s, y + 160 * s, r=24 * s, fill=STEEL2, w=8 * s)
    labels = ['L'] + [str(n) for n in range(1, 13)]
    for j, lab in enumerate(labels):
        col, row = j % 2, j // 2
        bx, by = x + (-70 if col == 0 else 70) * s, y + 80 * s - row * 100 * s
        on = lab in lit
        circ(d, bx, by, 40 * s, fill=(255, 230, 130) if on else (210, 214, 222), w=6 * s)
        ctext(d, bx, by, lab, int(36 * s), INK)
    if k13 > 0.05:  # the new button, glowing red, at the very top
        bx, by = x, y - 650 * s
        for r in (90, 70):
            circ(d, bx, by, r * s * k13, fill=(255, 60, 50, 50), outline=None, w=0)
        circ(d, bx, by, 46 * s * k13, fill=(255, 70, 60) if int(t * 3) % 2 else (210, 40, 40), w=7 * s)
        ctext(d, bx, by, '13', int(40 * s * k13), WHITE)

def display(d, x, y, w, h, txt, arrow=False, flicker=False, t=0):
    """The floor indicator above the doors: black screen, red LED number, an up arrow."""
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=16, fill=(20, 20, 24), w=8)
    on = not flicker or (t * 9) % 1 > 0.25
    if on: ctext(d, x + (30 if arrow else 0), y, txt, int(h * 0.62), LED)
    if arrow: c.poly(d, [(x - w / 2 + 50, y + h * 0.2), (x - w / 2 + 90, y - h * 0.25), (x - w / 2 + 130, y + h * 0.2)], LED, 0, None)

def cabin(d, x0, y0, x1, y1, gap=0.0, t=0):
    """Inside the elevator, looking at the doors. gap 0..1 = the doors sliding open onto the dark."""
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=STEEL)
    for k in range(1, 6): line(d, [(x0 + (x1 - x0) * k / 6, y0), (x0 + (x1 - x0) * k / 6, y1)], 4, STEEL3)
    cx, dw = (x0 + x1) / 2, (x1 - x0) * 0.34
    top, bot = y0 + (y1 - y0) * 0.18, y1 - 20
    rrect(d, cx - dw - 20, top - 20, cx + dw + 20, bot, r=6, fill=STEEL3, w=8)
    g = dw * gap
    if gap > 0:  # the dark beyond, with a faint green flicker
        fl = 1 if (t * 7) % 1 > 0.2 else 0.6
        d.rectangle([P(cx - g), P(top), P(cx + g), P(bot)], fill=tuple(int(v * fl) for v in VOID))
    for side in (-1, 1):
        xa, xb = (cx - dw, cx - g) if side < 0 else (cx + g, cx + dw)
        if xb - xa > 4: rrect(d, xa, top, xb, bot, r=2, fill=STEEL2, w=6)
    line(d, [(x0 + 40, y1 - 220), (x1 - 40, y1 - 220)], 14, STEEL3)  # handrail

def finger(d, x, y, k):
    """His hand coming in from the right to press a button at (x, y)."""
    ex = x + 40 + 300 * (1 - k)
    line(d, [(1040, y + 160), (ex + 40, y + 20)], 70, (140, 150, 166))  # sleeve
    line(d, [(1040, y + 160), (ex + 40, y + 20)], 56, (176, 186, 200))
    circ(d, ex + 30, y + 16, 44, fill=WHITE, w=8)
    line(d, [(ex + 10, y + 8), (ex - 30 + 30 * (1 - k), y)], 30, INK); line(d, [(ex + 10, y + 8), (ex - 30 + 30 * (1 - k), y)], 18, WHITE)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # the office at night, empty desks; he grabs his bag and heads for the elevator
        go = min(1, max(0, (t - pp[1]) / 2.0))
        p = c.cast(d, 'hale', 380 + 300 * go, 1700, s=1.2, la=-20, ra=40, look=1, face=f, t=t, ll=-6 + 10 * math.sin(t * 8) * (0 < go < 1), rl=6 - 10 * math.sin(t * 8) * (0 < go < 1))
        rrect(d, p['rh'][0] - 50, p['rh'][1], p['rh'][0] + 50, p['rh'][1] + 80, r=10, fill=(90, 60, 40), w=6)  # his bag
        if t > pp[0]: sign(d, 760, 700, '12 FLOORS', min(1, pop(t, pp[0])), 56, YEL, INK)
    elif i == 1:
        # close-up of the buttons; at "thirteen" a new one appears at the top
        buttons(d, 540, 1600, t, lit=('L',), k13=min(1, pop(t, pp[0], 0.4)), s=1.3)
        if t > pp[0]: starburst(d, 830, 480, min(1, pop(t, pp[0])) * 0.9, '13?!')
    elif i == 2:
        # in the elevator: him, and the floor directory on the wall that stops at 12
        cabin(d, 26, 60, 1054, 1860)
        rrect(d, 650, 520, 980, 1180, r=10, fill=(230, 226, 214), w=7)
        ctext(d, 815, 570, 'DIRECTORY', 32, INK)
        for n in range(12, 0, -1): ctext(d, 815, 620 + (12 - n) * 44, f'{n}  ............', 28, INK)
        if t > pp[0]: sign(d, 815, 1240, 'NO 13!', min(1, pop(t, pp[0])), 50, RED, WHITE)
        c.cast(d, 'hale', 330, 1820, s=1.45, la=-20, ra=-20, look=1, face=f, t=t)
    elif i == 3:
        # his finger skips the 13 and presses L
        k = min(1, max(0, (t - pp[1] + 0.5) / 0.5))
        lit = ('L',) if t > pp[1] else ()
        buttons(d, 420, 1500, t, lit=lit, k13=1, s=1.3)
        if t > pp[0] - 0.3: finger(d, 420 - 91, 1500 + 104, k)
    elif i == 4:
        # the indicator flips to an up arrow; his eyes go wide
        cabin(d, 26, 60, 1054, 1860)
        display(d, 540, 470, 420, 150, '8', arrow=t > pp[0], t=t)  # starts low: the next scene climbs 9-12
        c.cast(d, 'hale', 540, 1840, s=1.5, la=-20, ra=-20, look=0, face='o' if t > pp[0] else 'worried', t=t)
        if t > pp[0]: starburst(d, 840, 700, min(1, pop(t, pp[0])) * 0.6, 'UP?!')
    elif i == 5:
        # just the display: 10... 11... 12...
        n = '9' if t < pp[0] else ('10' if t < pp[1] else ('11' if t < pp[2] else '12'))
        display(d, 540, 900, 760, 420, n, arrow=True, t=t)
    else:
        # top: 13, flickering; bottom: the doors begin to slide apart onto the dark, him frozen in front
        display(d, 540, 560, 760, 420, '13', arrow=False, flicker=True, t=t)
        gap = min(1, max(0, (t - pp[1]) / 2.0)) * 0.45
        cabin(d, 26, 1026, 1054, 1860, gap=gap, t=t)
        c.cast(d, 'hale', 170, 1850, s=1.0, la=-20, ra=-20, look=1, face='scared', t=t)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .5), (1, .9), (2, .9), (3, .9), (4, .9), (5, .5), (5, .95), (6, .5), (6, .98)])
