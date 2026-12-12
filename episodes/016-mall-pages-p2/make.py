"""The Mall That Called My Name, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../016-mall-pages-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
guard, speaker, red_cap, lost_card, counter, DARK = p1.guard, p1.speaker, p1.red_cap, p1.lost_card, p1.counter, p1.DARK

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 2, ['A LOST CHILD CARD', 'WITH MY NAME'], 'FOLLOW FOR PART 3', 1180
SCENES = [
    [('dramatic whisper', 'So the speakers in the closed mall I guard had paged me by name to the toy store at 2:40 AM.')],
    [('nervous', 'Inside, every shelf was empty.')],
    [('gasps', 'But on the counter sat a little red cap'), ('gasps', 'with an H on it.'), ('gasps', 'My cap.')],
    [('nervous', 'I lost it when I was six.')],
    [('creeped out', 'Next to it, a yellow card.'), ('creeped out', 'Lost child.'), ('creeped out', 'Name: Hale.'),
     ('creeped out', 'Age: six.'), ('creeped out', 'June 1998'), ('creeped out', "in my mom's handwriting.")],
    [('scared', 'Then the speakers crackled again.'), ('scared', 'Same voice.')],
    [('scared', '"Hale, please.'), ('scared', 'Your mother is waiting."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
BRIGHT = (255, 240, 200, 60)  # the 1998 flashback: a warm, sunny mall

def panels(i, t, T):
    if i in (0, 2, 4): return [(ONE, 'toy_store', (432, 1100))]
    if i == 1: return [(ONE, 'toy_store', (432, 760))]
    if i == 3: return [(TOP, 'toy_store', (432, 700), BRIGHT), (BOT, 'speed', (40, 40, 60), (52, 52, 76))]
    return [(ONE, 'toy_store', (432, 760), (20, 10, 40, 90))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][12][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][2][0], g[2]['t0']],
            lambda: [g[0]['words'][6][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0'], g[2]['t0'], g[3]['t0'], g[4]['t0'], g[5]['words'][2][0]],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[0], 'whoosh')], 5: lambda: [(pp[0], 'whirr')], 6: lambda: [(pp[1], 'whirr')]}.get(i, list)()

def kid(d, x, y, t, s=0.6, face='big', **kw):
    """Six-year-old Hale in the red cap (1998)."""
    p = c.cast(d, 'hale', x, y, s=s, shirt=(250, 200, 60), face=face, t=t, **kw)
    hx, hy = p['head']
    red_cap(d, hx, hy - 84 * s * 0.35, s=s * 0.62)
    return p

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off first frame: the lit counter, a red H cap and a yellow LOST CHILD card waiting on it
        counter(d, 1400)
        red_cap(d, 310, 1390, s=1.4)
        lost_card(d, 730, 1210, s=1.05, rows=4)
        if t > pp[0]: sign(d, 540, 950, 'MY NAME?!', min(1, pop(t, pp[0])), 70, RED, WHITE)
    elif i == 1:
        # he walks in past the bare shelves, torch sweeping
        sw = math.sin(t * 1.5) * 20
        guard(d, 300 + min(1, t / 2.5) * 200, 1840, t, s=1.15, face=f, look=1, torch=(-60 + sw, 520),
              ll=-6 + 10 * math.sin(t * 8), rl=6 - 10 * math.sin(t * 8))
        if t > pp[0]: sign(d, 760, 1250, 'EMPTY', min(1, pop(t, pp[0])), 64, YEL, INK)
    elif i == 2:
        # close on the counter: the cap pops on, the H flashes, then him leaning in
        counter(d, 1180)
        if t > pp[0]: red_cap(d, 540, 1170, s=2.0 * min(1, pop(t, pp[0])))
        if t > pp[1]: sign(d, 540, 900, 'H FOR HALE', min(1, pop(t, pp[1])), 60, YEL, INK)
        if t > pp[2]: sign(d, 540, 520, 'MY CAP.', min(1, pop(t, pp[2])), 70, RED, WHITE)
    elif i == 3:
        # top: 1998, little him in the red cap in this same store; bottom: him now, holding the cap
        kid(d, 540, 930, t, s=0.75, face='big', la=-140, ra=-40)
        sign(d, 820, 420, '1998', 1, 60, YEL, INK)
        p = guard(d, 400, 1840, t, s=1.0, face=f, look=1, ra=-60)
        rx, ry = p['rh']
        red_cap(d, rx + 70, ry, s=0.7)
        if t > pp[0]: sign(d, 790, 1350, 'AGE 6', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 4:
        # the card, huge, its lines appearing as he reads them
        counter(d, 1500)
        rows = sum(t > p for p in pp[1:5])
        lost_card(d, 540, 900, s=2.1, rows=rows)
        if t > pp[5]: sign(d, 540, 1350, "MOM'S WRITING", min(1, pop(t, pp[5])), 56, YEL, INK)
    elif i == 5:
        # the speakers wake up again over the store; he looks up, cap in hand
        on = min(1, pop(t, pp[0], 0.4)) if t > pp[0] else 0
        speaker(d, 300, 420, s=0.9, waves=on, t=t)
        speaker(d, 780, 420, s=0.9, waves=on, t=t + 0.4)
        p = guard(d, 540, 1840, t, s=1.2, face=f, look=0, ra=-60)
        rx, ry = p['rh']; red_cap(d, rx + 70, ry, s=0.7)
        if t > g[1]['t0']: sign(d, 540, 1020, 'SAME VOICE', min(1, pop(t, g[1]['t0'])), 56, RED, WHITE)
    else:
        # the page, in a bubble from the speaker; he backs away, terrified
        speaker(d, 540, 380, s=1.2, waves=1, t=t)
        k = min(1, pop(t, pp[0]))
        rrect(d, 110, 720 - 170 * k, 970, 720 + 170 * k, r=40, fill=(255, 244, 200), w=9)
        ctext(d, 540, 650, 'HALE, PLEASE.', int(70 * k), RED)
        if t > pp[1]: ctext(d, 540, 770, 'YOUR MOTHER IS WAITING', int(54 * min(1, pop(t, pp[1]))), INK)
        p = guard(d, 540, 1840, t, s=1.15, face='scared', look=0, lean=-8, ra=-60)
        rx, ry = p['rh']; red_cap(d, rx + 70, ry, s=0.7)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .9), (2, .9), (3, .9), (4, .5), (4, .95), (5, .9), (6, .98)])
