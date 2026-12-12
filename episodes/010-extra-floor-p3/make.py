"""The Extra Floor, Part 3, the ending (comic style, left open). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p2', HERE + '/../010-extra-floor-p2/make.py'); p2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p2)
desk_back, EERIE = p2.desk_back, p2.EERIE

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.8  # tail: the comment prompt
PART, HOOK, END_CARD, END_Y = 3, ['THE MAN AT MY', 'DESK HAD MY FACE'], 'TAKE THE STAIRS?', 1600
SCENES = [
    [('scared', 'So the man at my desk on the thirteenth floor had my face.')],
    [('scared', 'He smiled.'), ('scared', 'And stood up.')],
    [('panicked', 'I ran for the stairs.'), ('panicked', 'Twelve. Eleven. Ten.'), ('panicked', "I didn't stop until I was outside.")],
    [('serious', 'The next morning, I asked the building manager about the thirteenth floor.'), ('serious', 'She laughed.'),
     ('serious', '"There is no thirteenth floor."')],
    [('nervous', 'Then I sat down at my desk.'), ('nervous', 'And opened my email.')],
    [('whispering', 'One new message.'), ('whispering', 'Sent from my account.'), ('whispering', 'At 3:13 AM.'), ('whispering', 'To me.')],
    [('dramatic whisper', 'It said:'), ('dramatic whisper', '"Stop taking the elevator."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (8, 12, 40, 150)
SCREEN, SCREEN2 = (236, 240, 246), (200, 210, 226)
MANAGER = dict(skin=(176, 120, 84), hair='curly', hair_col=(220, 190, 120), shirt=(150, 60, 90), bottom='pants', bottom_col=(54, 58, 70),
               clip=None, pearls=False, specs=True)  # a one-off: the building manager

def panels(i, t, T):
    if i in (0, 1): return [(ONE, 'office', (540, 900), EERIE)]
    if i == 2: return [(TOP, 'speed', (70, 74, 80), (90, 94, 100)), (BOT, 'street', (540, 900), NIGHT)]
    if i in (3, 4): return [(ONE, 'office', (540, 900))]
    return [(ONE, 'speed', (30, 34, 44), (40, 46, 58))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][12][0]],
            lambda: [g[0]['t0'], g[1]['words'][1][0]],
            lambda: [g[1]['words'][0][0], g[1]['words'][1][0], g[1]['words'][2][0], g[2]['t0']],
            lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[1]['words'][1][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[1], 'whoosh')], 2: lambda: [(pp[3], 'whoosh')], 4: lambda: [(pp[0], 'beep')], 5: lambda: [(pp[0], 'beep')]}.get(i, list)()

# ---------- props ----------
def run(t, k=1.0): return math.sin(t * 13) * 24 * k

def stairs(d, t, signs):
    """A concrete stairwell: zigzag flights, railings, and the floor numbers he passes."""
    for k in range(3):
        y = 260 + k * 250
        c.poly(d, [(120, y + 200), (900, y), (960, y), (960, y + 40), (160, y + 240), (120, y + 240)], (170, 172, 176), 6)
        line(d, [(120, y + 120), (900, y - 80)], 8, (230, 200, 60))
    for j, txt in enumerate(('12', '11', '10')):
        k = signs[j]
        if k > 0.05:
            rrect(d, 220 - 60 * k, 440 + j * 190 - 50 * k, 220 + 60 * k, 440 + j * 190 + 50 * k, r=10, fill=(40, 40, 46), w=6)
            ctext(d, 220, 440 + j * 190, txt, int(64 * k), WHITE)

def email_screen(d, x0, y0, x1, y1, t, rows, opened=0.0):
    """His work inbox. rows 0..1 for each detail of the new message; opened > 0 shows the message body being typed out."""
    rrect(d, x0 - 26, y0 - 26, x1 + 26, y1 + 26, r=26, fill=(40, 42, 50), w=8)
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=SCREEN)
    d.rectangle([P(x0), P(y0), P(x1), P(y0 + 80)], fill=(60, 110, 200))
    ctext(d, x0 + 40, y0 + 40, 'INBOX', 44, WHITE, anchor='lm')
    if opened <= 0:
        labels = [('1 NEW MESSAGE', 60, INK), ('FROM: HALE (ME)', 50, RED), ('SENT: 3:13 AM', 50, RED), ('TO: HALE', 50, INK)]
        for j, (txt, size, col) in enumerate(labels):
            if rows[j] > 0.05:
                yy = y0 + 160 + j * 110
                rrect(d, x0 + 30, yy - 44, x1 - 30, yy + 44, r=10, fill=(255, 246, 200) if j == 0 else SCREEN2, w=4)
                ctext(d, x0 + 60, yy, txt, int(size * min(1, rows[j] + 0.4)), col, anchor='lm')
    else:
        ctext(d, x0 + 40, y0 + 140, 'FROM: HALE    3:13 AM', 40, RED, anchor='lm')
        msg = 'Stop taking the elevator.'
        shown = msg[:int(len(msg) * opened)]
        words, lines_, cur = shown.split(' '), [], ''
        for w in words:  # wrap at ~14 characters
            if len(cur) + len(w) > 14: lines_.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        lines_.append(cur)
        for j, l in enumerate(lines_): ctext(d, (x0 + x1) / 2, y0 + 330 + j * 120, l, 96, INK)

def chair(d):
    """His office chair: backrest, seat, pole, five-star base on wheels."""
    rrect(d, 630, 1290, 870, 1560, r=40, fill=(40, 40, 46), w=8)
    rrect(d, 600, 1560, 900, 1620, r=16, fill=(52, 52, 60), w=8)
    rrect(d, 736, 1620, 764, 1730, r=6, fill=(90, 92, 100), w=6)
    line(d, [(620, 1760), (750, 1730), (880, 1760)], 14, (60, 60, 68))
    for wx in (620, 750, 880): circ(d, wx, 1772, 16, fill=INK, w=4)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off first frame (Lesson 6): both of him at once, the double seated in his chair, the real Hale recoiling
        chair(d)
        c.cast(d, 'hale', 750, 1640, s=1.15, la=-20, ra=-20, look=-1, face='smile', t=t)
        c.cast(d, 'hale', 230, 1820, s=1.2, la=-150, ra=-20, look=1, face=f, lean=-8, t=t)
        if t > pp[0]: starburst(d, 830, 1000, min(1, pop(t, pp[0])) * 0.7, 'MY FACE')
    elif i == 1:
        # the double rises from the chair; the real Hale backs away, terrified
        up = min(1, max(0, (t - pp[1]) / 0.8))
        chair(d)
        c.cast(d, 'hale', 750, 1800 - 160 * (1 - up), s=1.15, la=-20, ra=-20, look=-1, face='smile', t=t)
        c.cast(d, 'hale', 230, 1820, s=1.2, la=-150, ra=-20, look=1, face='scared', lean=-8, t=t)
    elif i == 2:
        # top: down the stairs, 12, 11, 10; bottom: bursting out onto the street at night
        stairs(d, t, [min(1, pop(t, pp[j])) for j in range(3)])
        k = min(1, t / max(0.5, pp[3]))
        c.cast(d, 'hale', 200 + 600 * k, 950 if t < pp[3] else 980, s=0.8, la=-70, ra=60, ll=-6 + run(t), rl=6 - run(t), lean=14, look=1, face='scared', t=t)
        if t > pp[3]:
            c.cast(d, 'hale', 540, 1800, s=1.1, la=-150, ra=-150, look=0, face='o', t=t)
            starburst(d, 840, 1200, min(1, pop(t, pp[3])) * 0.6, 'OUT!')
    elif i == 3:
        # next morning, daylight: the building manager laughs it off
        c.girl(d, 760, 1740, s=1.15, la=-20, ra=-60 if t < pp[0] else -20, look=-1, face='big' if pp[0] <= t < pp[1] else 'smile', t=t, **MANAGER)
        c.cast(d, 'hale', 290, 1740, s=1.15, la=-20, ra=60, look=1, face='worried', t=t)
        if t > pp[0]: starburst(d, 820, 640, min(1, pop(t, pp[0])) * 0.6, 'HA!')
        if t > pp[1]: sign(d, 540, 860, '12 FLOORS. THAT\'S IT.', min(1, pop(t, pp[1])), 46, YEL, INK)
    elif i == 4:
        # back at his desk, the monitor glows; he clicks into his email
        c.cast(d, 'hale', 540, 1790, s=1.3, la=-20, ra=-20, look=0, face='worried', t=t)
        # his desk, from the front: top at his waist, front panel to the floor, keyboard and mug on top
        rrect(d, 120, 1690, 960, 1856, r=6, fill=(120, 82, 54), w=7)
        rrect(d, 70, 1640, 1010, 1700, r=8, fill=(150, 104, 70), w=7)
        rrect(d, 380, 1612, 700, 1642, r=6, fill=(70, 72, 80), w=5)
        rrect(d, 800, 1570, 860, 1642, r=8, fill=(230, 90, 70), w=5)
        if t > pp[0]: sign(d, 540, 800, 'INBOX (1)', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 5:
        email_screen(d, 110, 380, 970, 1240, t, [min(1, pop(t, p)) for p in pp])
        c.cast(d, 'hale', 540, 1850, s=1.0, la=-20, ra=-20, look=0, face='o' if t > pp[1] else 'worried', t=t)
    else:
        email_screen(d, 110, 380, 970, 1240, t, [1, 1, 1, 1], opened=min(1, max(0.01, (t - pp[0]) / 1.4)))

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .7), (2, .97), (3, .9), (4, .9), (5, .95), (6, .5), (6, .98)])
