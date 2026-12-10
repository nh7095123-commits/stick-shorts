"""The Night Shift at My Desk, Part 3 (comic style, the ending). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p2', HERE + '/../005-night-shift-p2/make.py'); p2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p2)
closet, closet_props, walt_sitting, soup, chair = p2.closet, p2.closet_props, p2.walt_sitting, p2.soup, p2.chair  # same closet as part 2

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the comment prompt
PART, HOOK, END_CARD, END_Y = 3, ['WHY WAS HE IN', 'THE CLOSET?'], 'KEEP HIS SECRET?', 640
SCENES = [
    [('dramatic', 'So the man who retired two years ago'), ('dramatic', 'was living in our supply closet.')],
    [('confused', 'I asked him why.'), ('serious', 'He sighed.'), ('serious', '"Retirement was boring."'), ('serious', '"Golf. Crosswords. Golf again."')],
    [('amused', '"So I came back."'), ('amused', '"Nobody noticed."'), ('amused', '"They never turned off my badge."')],
    [('worried', 'Then he showed me every report I turned in.'), ('worried', 'He had fixed all my typos.')],
    [('warm', 'I should have told my boss.'), ('warm', 'Instead, I brought him soup.')],
    [('dramatic', 'The next morning, my boss called me in.'), ('cheerful', '"Your work has been amazing."'), ('cheerful', '"You\'re getting a promotion."')],
    [('dramatic whisper', 'Then he leaned in and whispered,'), ('dramatic whisper', '"Tell my dad I said hi."')],
]
ONE = (26, 60, 1054, 1860)
NIGHT = (8, 12, 40, 170)
WALL = (92, 70, 66)

def panels(i, t, T):
    if i in (0, 4): return [(ONE, 'speed', WALL, WALL)]  # the closet, drawn in scene()
    if i == 1: return [(ONE, 'speed', (90, 60, 40), (110, 76, 50))]
    if i == 2: return [(ONE, 'office', (540, 900), NIGHT)]
    if i == 3: return [(ONE, 'speed', (236, 236, 226), (222, 222, 210))]
    if i == 5: return [(ONE, 'office', (540, 900))]
    return [(ONE, 'speed', (40, 26, 46), (56, 38, 64))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][5][0], g[1]['words'][5][0]],
            lambda: [g[1]['t0'], g[3]['words'][0][0], g[3]['words'][1][0], g[3]['words'][2][0]],
            lambda: [g[0]['t0'], g[2]['words'][5][0]],
            lambda: [g[0]['words'][5][0], g[1]['words'][5][0]],
            lambda: [g[1]['words'][4][0]],
            lambda: [g[0]['words'][5][0], g[2]['words'][3][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][2][0]]][i]()

# ---------- props ----------
def badge(d, x, y, k, t):
    """Walt's old ID badge on its lanyard, still ACTIVE."""
    if k <= 0.05: return
    w, h = 230 * k, 300 * k
    line(d, [(x - 60 * k, y - h - 200 * k), (x, y - h), (x + 60 * k, y - h - 200 * k)], 10 * k, (40, 120, 200))
    rrect(d, x - w, y - h, x + w, y + h, r=22 * k, fill=WHITE, w=8)
    rrect(d, x - w, y - h, x + w, y - h + 90 * k, r=22 * k, fill=(30, 150, 140), w=8)
    ctext(d, x, y - h + 46 * k, 'STAFF ID', 40 * k, WHITE)
    rrect(d, x - 120 * k, y - h + 120 * k, x + 120 * k, y + 20 * k, r=12 * k, fill=(214, 226, 236), w=6)
    circ(d, x, y - 80 * k, 56 * k, fill=(232, 196, 166), w=6)  # tiny Walt photo: bald head, specs, mustache
    for sx in (-1, 1): circ(d, x + sx * 22 * k, y - 86 * k, 14 * k, fill=None, w=4)
    line(d, [(x - 26 * k, y - 50 * k), (x + 26 * k, y - 50 * k)], 9 * k, (205, 205, 210))
    ctext(d, x, y + 70 * k, 'WALT', 54 * k, INK)
    rrect(d, x - 150 * k, y + 130 * k, x + 150 * k, y + 200 * k, r=10 * k, fill=(60, 170, 90), w=6)
    ctext(d, x, y + 165 * k, 'ACTIVE', 40 * k, WHITE)

def report(d, x0, y0, x1, y1, k_marks, t):
    """One of her reports, covered in Walt's red-pen fixes."""
    rrect(d, x0, y0, x1, y1, r=10, fill=WHITE, w=8)
    ctext(d, (x0 + x1) / 2, y0 + 70, 'Q4 REPORT', 54, INK)
    for r in range(9):
        y = y0 + 170 + r * 70
        line(d, [(x0 + 60, y), (x1 - 60 - 120 * (r % 3), y)], 10, (150, 156, 170))
    for j, (mx, my) in enumerate(((0.3, 0), (0.62, 2), (0.42, 4), (0.7, 6), (0.25, 8))):
        k = min(1, max(0, k_marks * 5 - j))
        if k <= 0.05: continue
        cx, cy = x0 + (x1 - x0) * mx, y0 + 170 + my * 70
        d.ellipse([P(cx - 80 * k), P(cy - 34 * k), P(cx + 80 * k), P(cy + 34 * k)], outline=RED, width=P(7))
        if j % 2 == 0: text(d, cx + 120, cy - 40, 'sp?', 34 * k, RED)

def photo(d, x, y, k):
    """A framed photo on the boss's desk: little Dave on Walt's shoulders."""
    if k <= 0.05: return
    rrect(d, x - 110 * k, y - 140 * k, x + 110 * k, y + 20 * k, r=8 * k, fill=(150, 104, 70), w=7)
    rrect(d, x - 90 * k, y - 120 * k, x + 90 * k, y, r=4 * k, fill=(180, 220, 240), w=4)
    circ(d, x, y - 40 * k, 30 * k, fill=(232, 196, 166), w=4)  # Walt
    for sx in (-1, 1): circ(d, x + sx * 11 * k, y - 44 * k, 7 * k, fill=None, w=3)
    line(d, [(x - 12 * k, y - 28 * k), (x + 12 * k, y - 28 * k)], 5 * k, (205, 205, 210))
    circ(d, x, y - 92 * k, 20 * k, fill=(240, 200, 170), w=4)  # little Dave on top
    d.chord([P(x - 22 * k), P(y - 116 * k), P(x + 22 * k), P(y - 84 * k)], 180, 360, fill=(196, 96, 40), outline=INK, width=P(3))

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # Walt at his tiny closet desk, she stands in the doorway; it moves from frame one: the lamp, kettle, typing
        closet(d)
        closet_props(d, t, [None] * 4, walt=lambda: walt_sitting(d, t, face_='smile', la=-60 + 10 * math.sin(t * 14), ra=60 - 10 * math.sin(t * 14)))
        c.cast(d, 'priya', 150, 1720, s=1.1, la=-150, ra=-20, look=1, face=f, t=t)
        sign(d, 820, 640, '2 YEARS!', min(1, pop(t, pp[0])), 64)
        starburst(d, 300, 700, min(1, pop(t, pp[1])) * 0.7, 'IN HERE?!')
    elif i == 1:
        # close-up of Walt, the boring retirement popping up beside him, never over his face
        sighing = t > pp[0]
        c.cast(d, 'walt', 380, 1820, s=1.75, la=-20, ra=-20, look=1, face='flat' if sighing else 'smile', t=t)
        if sighing:  # a sigh puff
            k = min(1, pop(t, pp[0]))
            for j in range(3): circ(d, 640 + j * 50, 760 - j * 30, (34 - j * 6) * k, fill=(240, 240, 245), w=5)
        for j, (txt, y) in enumerate((('GOLF', 900), ('CROSSWORDS', 1100), ('GOLF AGAIN', 1300))):
            k = min(1, pop(t, pp[j + 1]))
            if k > 0.05: sign(d, 820, y, txt, k, 46, (60, 150, 80) if j != 1 else (60, 110, 190))
    elif i == 2:
        # the dark office: Walt strolls in past the empty desks, flashing his badge
        k, sw = min(1, t / 2.0), math.sin(t * 9) * 16 * (t < 2.0)
        p = c.cast(d, 'walt', 160 + 240 * k, 1700, s=1.15, la=-20 - sw, ra=110, ll=-6 + sw, rl=6 - sw, look=1, face='smug', t=t)
        badge(d, 790, 1050, min(1, pop(t, pp[1])) * 0.9, t)
        c.cast(d, 'priya', 940, 1750, s=0.8, la=-150, ra=-150, look=-1, face=f, t=t)
        if t > pp[1]: starburst(d, 790, 560, min(1, pop(t, pp[1])) * 0.6, 'BEEP!')
    elif i == 3:
        # her report, red pen everywhere; she cringes
        report(d, 170, 330, 910, 1220, max(0, (t - pp[0]) / 2.5), t)
        c.cast(d, 'priya', 280, 1760, s=1.05, la=-150, ra=-150, look=1, face=f, t=t)  # hands on her cheeks
        c.cast(d, 'walt', 800, 1760, s=1.05, la=-20, ra=120, look=-1, face='smug', t=t)  # holding up the red pen
        if t > pp[1]: starburst(d, 540, 1380, min(1, pop(t, pp[1])) * 0.6, 'OOPS')
    elif i == 4:
        # she hands him a bowl of soup across the tiny desk; both smile
        closet(d)
        closet_props(d, t, [None] * 4, walt=lambda: walt_sitting(d, t, face_='smile' if t > pp[0] else 'flat'))
        give = min(1, max(0, (t - pp[0] + 0.6) / 0.6))
        p = c.cast(d, 'priya', 160 + 60 * give, 1720, s=1.1, la=-20, ra=60 + 30 * give, look=1, face=f, t=t)
        soup(d, p['rh'][0] + 40, p['rh'][1] - 20)
        if t > pp[0]: sign(d, 560, 640, 'THANK YOU, KID', min(1, pop(t, pp[0])), 50, YEL, INK)
    elif i == 5:
        # the boss's office: Dave beams
        c.cast(d, 'priya', 260, 1700, s=1.15, la=-20, ra=-20, look=1, face=f if t < pp[1] else 'big', t=t)
        c.cast(d, 'dave', 800, 1700, s=1.15, la=-20, ra=130, look=-1, face='big', t=t)
        if t > pp[1]: starburst(d, 540, 760, min(1, pop(t, pp[1])) * 0.8, 'PROMOTED!')
    else:
        # close-up: Dave leans in and whispers; her jaw drops; the photo again, bigger
        lean = min(1, t / 0.8)
        c.cast(d, 'dave', 760 - 60 * lean, 1820, s=1.6, la=-20, ra=-130, lean=-10 * lean, look=-1, face='smile', t=t)  # hand by his mouth (smiling: the owner hates him looking mad)
        c.cast(d, 'priya', 230, 1820, s=1.45, la=-20, ra=-20, look=1, face='o' if t > pp[1] else f, t=t)
        photo(d, 540, 980, min(1, pop(t, pp[1])) * 1.8)
        if t > pp[1]: starburst(d, 240, 1080, min(1, pop(t, pp[1] + 0.2)) * 0.6, 'DAD?!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .1), (0, .9), (1, .9), (2, .9), (3, .9), (4, .9), (5, .9), (6, .5), (6, .98)])
