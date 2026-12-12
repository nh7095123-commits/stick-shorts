"""The Mall That Called My Name, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['THE DEAD MALL', 'CALLED MY NAME'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('nervous', "I'm the night guard at a mall that closed two years ago.")],
    [('nervous', 'Every speaker in the building is unplugged.')],
    [('creeped out', 'Last night at 2:40 AM, every one of them crackled on.')],
    [('dramatic whisper', "And a woman's voice said,"), ('dramatic whisper', '"Would Hale please come to the toy store?"')],
    [('nervous', 'There is one Hale in that building.'), ('nervous', 'Me.')],
    [('scared', 'The toy store has been empty for two years.')],
    [('scared', 'But when I got there, the shutter was up'), ('scared', 'and the lights inside were on.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
DARK = (6, 10, 40, 120)
NAVY = (44, 62, 110)  # his guard shirt
LED = (255, 50, 40)

def panels(i, t, T):
    if i in (0, 4): return [(ONE, 'mall_night', (432, 900), DARK)]
    if i in (1, 3): return [(ONE, 'speed', (22, 26, 40), (32, 38, 56))]
    if i == 2: return [(TOP, 'speed', (14, 14, 18), (24, 24, 30)), (BOT, 'mall_night', (432, 500), DARK)]
    if i == 5: return [(ONE, 'speed', (18, 22, 34), (26, 30, 46))]
    return [(ONE, 'toy_store', (432, 760))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][6][0]],
            lambda: [g[0]['words'][3][0], g[0]['words'][9][0]],
            lambda: [g[1]['t0']],
            lambda: [g[1]['t0']],
            lambda: [g[0]['words'][6][0]],
            lambda: [g[0]['words'][6][0], g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(0.05, 'whirr')], 2: lambda: [(pp[1], 'whirr')], 3: lambda: [(pp[0], 'whirr')], 6: lambda: [(pp[0], 'creak')]}.get(i, list)()

# ---------- props (parts 2 and 3 import these) ----------
def guard(d, x, y, t, s=1.2, face='worried', look=0, torch=None, **kw):
    """Hale in his navy guard shirt. torch=(angle in degrees, length): a flashlight beam drawn BEHIND him, the torch in his right hand."""
    if torch:
        ang, ln = torch
        hx, hy = x + 120 * s, y - 250 * s  # roughly his right hand
        a = math.radians(ang)
        ex, ey = hx + math.cos(a) * ln, hy + math.sin(a) * ln
        nx, ny = -math.sin(a), math.cos(a)
        for k, al in ((1.0, 40), (0.6, 60)):
            w = ln * 0.32 * k
            c.poly(d, [(hx, hy), (ex + nx * w, ey + ny * w), (ex - nx * w, ey - ny * w)], (255, 240, 170, al), 0, None)
    p = c.cast(d, 'hale', x, y, s=s, shirt=NAVY, face=face, look=look, t=t, ra=kw.pop('ra', -50 if torch else 18), **kw)
    if torch:
        rx, ry = p['rh']
        line(d, [(rx, ry), (rx + math.cos(math.radians(torch[0])) * 50 * s, ry + math.sin(math.radians(torch[0])) * 50 * s)], 22 * s, INK)
        line(d, [(rx, ry), (rx + math.cos(math.radians(torch[0])) * 50 * s, ry + math.sin(math.radians(torch[0])) * 50 * s)], 12 * s, (70, 72, 80))
    return p

def speaker(d, x, y, s=1.0, waves=0.0, t=0, word=None, plug=False):
    """A round ceiling speaker on a short rod; waves 0..1 = crackling sound rings; word = what comes out of it."""
    line(d, [(x, y - 120 * s), (x, y - 40 * s)], 12 * s, INK)
    d.ellipse([P(x - 110 * s), P(y - 46 * s), P(x + 110 * s), P(y + 46 * s)], fill=(200, 204, 212), outline=INK, width=P(8 * s))
    d.ellipse([P(x - 80 * s), P(y - 26 * s), P(x + 80 * s), P(y + 26 * s)], fill=(60, 64, 74), outline=INK, width=P(5 * s))
    for k in range(-3, 4): line(d, [(x + k * 20 * s, y - 20 * s), (x + k * 20 * s, y + 20 * s)], 4 * s, (110, 114, 124))
    if plug:  # the cut cable hanging down, plug end free
        line(d, [(x + 60 * s, y + 30 * s), (x + 90 * s, y + 200 * s), (x + 60 * s, y + 330 * s)], 10 * s, INK)
        rrect(d, x + 36 * s, y + 320 * s, x + 84 * s, y + 380 * s, r=8 * s, fill=(40, 40, 44), w=6 * s)
        for px in (48, 72): line(d, [(x + px * s, y + 380 * s), (x + px * s, y + 410 * s)], 8 * s, (200, 170, 60))
    if waves > 0.05:
        for k in range(3):
            r = (70 + 60 * k + 30 * ((t * 2) % 1)) * s * waves
            d.arc([P(x - r * 1.6), P(y + 20 * s - r * 0.2), P(x + r * 1.6), P(y + 20 * s + r * 1.1)], 30, 150, fill=(255, 230, 120), width=P(8 * s))
        if word: ctext(d, x, y + 220 * s * waves, word, int(64 * s * waves), YEL, stroke=4, sc=INK)

def red_cap(d, x, y, s=1.0):
    """The little red cap with a white H, brim to the right."""
    d.pieslice([P(x - 90 * s), P(y - 90 * s), P(x + 90 * s), P(y + 90 * s)], 180, 360, fill=(220, 40, 40), outline=INK, width=P(7 * s))
    line(d, [(x - 92 * s, y), (x + 170 * s, y + 6 * s)], 26 * s, INK); line(d, [(x - 86 * s, y), (x + 164 * s, y + 6 * s)], 14 * s, (190, 30, 30))
    ctext(d, x - 10 * s, y - 42 * s, 'H', int(70 * s), WHITE, stroke=3, sc=INK)

def lost_card(d, x, y, s=1.0, rows=4, tilt=0):
    """The yellow LOST CHILD card; rows = how many lines are filled in (0..4)."""
    rrect(d, x - 210 * s, y - 150 * s, x + 210 * s, y + 150 * s, r=10 * s, fill=(255, 220, 70), w=7 * s)
    ctext(d, x, y - 105 * s, 'LOST CHILD', int(54 * s), RED)
    lines_ = ['NAME: HALE', 'AGE: 6', 'RED CAP', 'JUNE 1998']
    for j in range(min(rows, 4)): ctext(d, x - 170 * s, y - 40 * s + j * 50 * s, lines_[j], int(38 * s), INK, anchor='lm')

def counter(d, y, s=1.0, lit=True):
    """The toy store counter, close up: top edge at y."""
    if lit:
        for r in (520, 380): d.ellipse([P(540 - r), P(y - r * 0.5), P(540 + r), P(y + r * 0.2)], fill=(255, 230, 150, 40))
    rrect(d, 60, y, 1020, y + 70, r=10, fill=(240, 236, 220), w=8)
    rrect(d, 100, y + 70, 980, min(y + 560, 1856), r=10, fill=(40, 96, 130), w=8)  # never past the panel's bottom edge

def storefront(d, x0, y0, x1, y1, up=0.0, lit=False, t=0):
    """A mall shop front with a TOYS sign; up 0..1 = the shutter rolled up."""
    rrect(d, x0 - 30, y0 - 120, x1 + 30, y0 - 10, r=10, fill=(40, 60, 100), w=7)
    for j, ch in enumerate('TOYS'):
        ctext(d, (x0 + x1) / 2 + (j - 1.5) * 80, y0 - 65, ch, 72, [(240, 90, 60), (250, 200, 50), (80, 180, 120), (90, 150, 240)][j])
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(255, 236, 170) if lit else (16, 18, 26), outline=INK, width=P(8))
    sh = y0 + (y1 - y0) * (1 - up)
    if sh > y0 + 6:
        d.rectangle([P(x0), P(y0), P(x1), P(sh)], fill=(120, 126, 140), outline=INK, width=P(6))
        for yy in range(int(y0 + 30), int(sh), 34): line(d, [(x0 + 8, yy), (x1 - 8, yy)], 4, (90, 96, 110))

def clock_led(d, x, y, txt, w=760, h=300, t=0, blink=False):
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=20, fill=(18, 18, 22), w=8)
    if not blink or (t * 2) % 1 > 0.3: ctext(d, x, y, txt, int(h * 0.5), LED)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off first frame: him alone in the dark mall, torch up at a speaker that is crackling his name
        speaker(d, 760, 420, s=1.25, waves=min(1, 0.5 + t), t=t, word='HALE...')
        speaker(d, 230, 520, s=0.8, waves=min(1, 0.3 + t) * 0.8, t=t)
        guard(d, 400, 1760, t, s=1.3, face='scared' if t < 1.8 else f, look=1, torch=(-48, 720))
        if t > pp[0]: sign(d, 700, 1010, 'CLOSED 2 YEARS', min(1, pop(t, pp[0])), 50, YEL, INK)
    elif i == 1:
        # close-up: the speaker's cable is cut and the plug hangs loose
        speaker(d, 540, 640, s=2.2, plug=True)
        if t > pp[0]: sign(d, 540, 1500, 'UNPLUGGED', min(1, pop(t, pp[0])), 80, RED, WHITE)
    elif i == 2:
        # top: 2:40 AM; bottom: every speaker in the atrium crackles on
        clock_led(d, 540, 560, '2:40 AM' if t > pp[0] else '2:39 AM', t=t)
        on = min(1, pop(t, pp[1], 0.4)) if t > pp[1] else 0
        for k, (sx, sy) in enumerate(((180, 1200), (540, 1140), (900, 1200))):
            speaker(d, sx, sy, s=0.7, waves=on, t=t + k * 0.3)
        guard(d, 540, 1830, t, s=0.85, face=f, look=0, torch=(-90, 380))
    elif i == 3:
        # the big speaker, and the page itself in a jagged bubble
        speaker(d, 540, 420, s=1.6, waves=1, t=t)
        if t > pp[0]:
            k = min(1, pop(t, pp[0]))
            rrect(d, 110, 760 - 200 * k, 970, 760 + 200 * k, r=40, fill=(255, 244, 200), w=9)
            for j, l in enumerate(('WOULD HALE PLEASE', 'COME TO THE', 'TOY STORE?')):
                ctext(d, 540, 660 + j * 100, l, int(70 * k), RED if 'HALE' in l else INK)
        guard(d, 540, 1840, t, s=1.15, face=f, look=0)
    elif i == 4:
        # him, tiny and alone in the huge dark atrium; at "Me." he points at himself
        me = t > pp[0]
        guard(d, 540, 1700, t, s=1.0, face=f, look=0, la=-150 if me else -20, torch=None)
        if me: sign(d, 540, 1000, '1 HALE: ME', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 5:
        # the toy store, dark and shuttered, two years of dust; he walks up with his torch
        storefront(d, 200, 520, 880, 1300, up=0, lit=False)
        guard(d, 180 + min(1, t / 3) * 140, 1820, t, s=1.0, face=f, look=1, torch=(-40, 420),
              ll=-6 + 10 * math.sin(t * 8), rl=6 - 10 * math.sin(t * 8))
        if t > pp[0]: sign(d, 740, 1420, 'EMPTY SINCE 2024', min(1, pop(t, pp[0])), 48, YEL, INK)
    else:
        # the store with its shutter up and lights on; he freezes at the door
        guard(d, 260, 1840, t, s=1.15, face='scared', look=1, torch=(-30, 300))
        if t > pp[0]: sign(d, 700, 520, 'SHUTTER UP', min(1, pop(t, pp[0])), 56, YEL, INK)
        if t > pp[1]: sign(d, 760, 1250, 'LIGHTS ON', min(1, pop(t, pp[1])), 60, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .9), (2, .9), (3, .9), (4, .9), (5, .9), (6, .5), (6, .98)])
