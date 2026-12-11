"""My Boss Fired Me on My Birthday, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../012-birthday-fired-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
cake, laptop, cardbox, GRANT, RECEP = p1.cake, p1.laptop, p1.cardbox, p1.GRANT, p1.RECEP

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 2, ['PAGE 9 OF MY', 'CONTRACT'], 'FOLLOW FOR PART 3', 560
SCENES = [
    [('sad', 'My boss fired me on my birthday and kept my laptop.')],
    [('mysterious', 'On my way out, the receptionist whispered:'), ('mysterious', 'check page nine of your contract.')],
    [('determined', 'So I did.'), ('determined', 'Anything I built on my own time belongs to me.')],
    [('determined', 'My app was built on my own time.'), ('determined', 'Every line of it.')],
    [('curious', 'A week later, I got an anonymous email.'), ('curious', 'An investor meeting.'), ('curious', 'Friday, ten AM.'),
     ('curious', "Topic: Grant's new app.")],
    [('angry', 'It was my app.'), ('angry', 'He was pitching my app.')],
    [('determined', 'So on Friday, I put on my best suit.'), ('determined', 'And I walked into the meeting, right in the middle of his pitch.')],
]
ONE = (26, 60, 1054, 1860)
SUIT = (34, 38, 52)

def panels(i, t, T):
    if i in (0, 1): return [(ONE, 'office', (540, 900))]
    if i == 3: return [(ONE, 'bedroom', (540, 900))]
    if i in (5, 6): return [(ONE, 'office', (540, 900), (20, 30, 60, 70))]
    return [(ONE, 'speed', (230, 220, 200), (240, 232, 214))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][9][0]],
            lambda: [g[1]['words'][1][0]],
            lambda: [g[1]['words'][5][0]],
            lambda: [g[1]['t0']],
            lambda: [g[0]['words'][6][0], g[1]['t0'], g[2]['t0'], g[3]['words'][1][0]],
            lambda: [g[1]['words'][2][0]],
            lambda: [g[0]['words'][6][0], g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'beep')], 4: lambda: [(pp[0], 'beep')], 6: lambda: [(pp[1], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def contract(d, k, hl):
    """Page nine, with the clause highlighted."""
    if k <= 0.05: return
    w, h = 400 * k, 520 * k
    rrect(d, 540 - w, 1060 - h, 540 + w, 1060 + h, r=8, fill=(252, 250, 244), w=8)
    ctext(d, 540, 1060 - h + 70 * k, 'EMPLOYMENT CONTRACT', int(44 * k), INK)
    for r in range(9):
        y = 1060 - h + (170 + r * 80) * k
        if r == 4:
            if hl: d.rectangle([P(540 - w + 40), P(y - 34 * k), P(540 + w - 40), P(y + 34 * k)], fill=(255, 236, 90))
            ctext(d, 540, y, 'WORK ON YOUR OWN TIME = YOURS', int(36 * k), INK)
        else:
            line(d, [(540 - w + 60, y), (540 + w - 60 - (r * 37 % 120), y)], 10 * k, (190, 190, 200))
    ctext(d, 540, 1060 + h - 50 * k, '- 9 -', int(36 * k), (80, 80, 90))

def code_screen(d, x, y, t):
    rrect(d, x - 200, y - 260, x + 200, y, r=10, fill=(30, 32, 40), w=7)
    cols = [(120, 220, 140), (240, 200, 90), (130, 180, 250), (230, 120, 160)]
    n = int(t * 5) % 12 + 1
    for r in range(min(n, 9)):
        line(d, [(x - 170 + (r % 3) * 24, y - 230 + r * 24), (x - 40 + (r * 53 % 120), y - 230 + r * 24)], 10, cols[r % 4])
    rrect(d, x - 230, y, x + 230, y + 30, r=8, fill=(70, 74, 84), w=6)

def clock(d, x, y, txt):
    rrect(d, x - 110, y - 50, x + 110, y + 50, r=12, fill=(20, 20, 26), w=6)
    ctext(d, x, y, txt, 56, RED)

def email(d, k, rows):
    if k <= 0.05: return
    w, h = 420 * k, 440 * k
    rrect(d, 540 - w, 1000 - h, 540 + w, 1000 + h, r=16, fill=WHITE, w=8)
    d.rectangle([P(540 - w + 6), P(1000 - h + 6), P(540 + w - 6), P(1000 - h + 100 * k)], fill=(60, 120, 200))
    ctext(d, 540, 1000 - h + 54 * k, 'NEW MESSAGE', int(44 * k), WHITE)
    lines = ['FROM: (anonymous)', 'INVESTOR MEETING', 'FRIDAY, 10 AM', "TOPIC: GRANT'S NEW APP"]
    for r in range(rows):
        ctext(d, 540, 1000 - h + (190 + r * 110) * k, lines[r], int((40 if r else 34) * k), RED if r == 3 else INK)

def pitch_screen(d, t):
    rrect(d, 140, 640, 940, 1140, r=10, fill=WHITE, w=8)
    rrect(d, 440, 720, 640, 920, r=40, fill=(90, 170, 240), w=6)  # the app icon, his old one
    ctext(d, 540, 820, 'APP', 54, WHITE, stroke=4)
    ctext(d, 540, 1020, "GRANT'S NEW APP", 50, INK)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # recap for anyone new: fired, holding a box and his cake; Grant keeps the laptop
        c.cast(d, 'hale', 300, 1780, s=1.15, la=-60, ra=-60, look=1, face='worried', t=t)
        cardbox(d, 300, 1650, 0.9); cake(d, 300, 1542, 0.42, t=t)
        p = c.guy(d, 780, 1780, s=1.15, la=-20, ra=-60, look=-1, face='smug', t=t, **GRANT)
        laptop(d, 720, 1560, 0.8)
        if t > pp[0]: sign(d, 760, 760, 'MINE NOW', min(1, pop(t, pp[0])), 56, RED, WHITE)
    elif i == 1:
        # the receptionist leans in and whispers
        c.girl(d, 330, 1800, s=1.15, la=-20, ra=60, look=1, face='smile', t=t, lean=8, **RECEP)
        c.cast(d, 'hale', 760, 1800, s=1.15, la=-60, ra=-60, look=-1, face='o' if t > pp[0] else 'flat', t=t)
        cardbox(d, 760, 1670, 0.9)
        if t > pp[0]: sign(d, 540, 640, 'PAGE 9', min(1, pop(t, pp[0])), 84, YEL, INK)
    elif i == 2:
        contract(d, min(1, pop(t, 0.2, 0.4)), t > pp[0])
        if t > pp[0]: starburst(d, 780, 1720, min(1, pop(t, pp[0])) * 1.0, 'MINE!')
    elif i == 3:
        # late nights at home, building it himself
        code_screen(d, 640, 1420, t)
        clock(d, 840, 560, '2:14 AM')
        c.cast(d, 'hale', 300, 1850, s=1.1, la=-20, ra=60, look=1, face='smile', t=t)
        if t > pp[0]: sign(d, 540, 760, 'MY OWN TIME', min(1, pop(t, pp[0])), 60, (60, 120, 200), WHITE)
    elif i == 4:
        rows = 1 + sum(t > p for p in pp[1:])
        email(d, min(1, pop(t, pp[0], 0.4)) if t > pp[0] - 0.3 else 0, rows)
    elif i == 5:
        # Grant at the front of the room, pitching Hale's app
        pitch_screen(d, t)
        c.guy(d, 760, 1840, s=1.1, la=-20, ra=150, look=-1, face='smug', t=t, **GRANT)
        if t > pp[0]: sign(d, 340, 1300, 'MY APP', min(1, pop(t, pp[0])), 72, RED, WHITE)
    else:
        # suit on; he walks in mid-pitch
        pitch_screen(d, t)
        walk = min(1, max(0, (t - pp[1]) / 1.2))
        c.guy(d, 800, 1840, s=1.0, la=-20, ra=150 if t < pp[1] + 0.6 else -20, look=-1, face='smug' if t < pp[1] + 0.6 else 'o', t=t, **GRANT)
        c.cast(d, 'hale', 120 + 260 * walk, 1840, s=1.1, la=-20, ra=-20, look=1, face='flat', t=t, shirt=SUIT)
        if t > pp[0] and t < pp[1]: sign(d, 360, 1300, 'BEST SUIT', min(1, pop(t, pp[0])), 54, YEL, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .9), (3, .9), (4, .97), (5, .9), (6, .4), (6, .97)])
