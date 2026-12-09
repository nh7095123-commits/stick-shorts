"""The Night Shift at My Desk, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['SOMEONE DOES MY', 'JOB AT NIGHT'], 'FOLLOW FOR PART 2', 960
SCENES = [
    [('playfully annoyed', 'I started a new office job,'), ('playfully annoyed', 'and on day one, I left a spreadsheet half done.')],
    [('gasps', 'The next morning, it was finished.'), ('gasps', 'Perfectly.')],
    [('confused', 'Every formula fixed,'), ('confused', 'and in the very last cell,'), ('confused', 'a tiny smiley face.')],
    [('dramatic, amused', 'So I tested it.'), ('dramatic, amused', 'I left a sticky note on my monitor:'), ('dramatic, amused', '"Who are you?"')],
    [('dramatic', 'The next morning, a reply was typed into my spreadsheet.'), ('dramatic', '"Walt."'), ('dramatic', '"I had this desk first."')],
    [('nervous', 'I asked my boss who Walt was.'), ('nervous', 'He went pale.')],
    [('dramatic whisper', 'Walt retired two years ago.')],
    [('creeped out', 'That night, at home, I checked my work account.'), ('creeped out', 'It had just logged in.'), ('creeped out', 'At 11:52 P.M.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
GREEN, CELL, HEAD, NOTE = (110, 200, 120), (248, 250, 252), (30, 150, 140), (255, 226, 90)
ROWS, COLS = 6, 5

def panels(i, t, T):
    if i in (0, 3, 5): return [(ONE, 'office', (540, 900))]
    if i == 1: return [(TOP, 'office', (540, 700)), (BOT, 'speed', (40, 70, 60), (55, 95, 80))]
    if i == 2: return [(ONE, 'speed', (236, 236, 226), (222, 222, 210))]
    if i == 4: return [(ONE, 'speed', (26, 30, 52), (38, 44, 72))]
    if i == 6: return [(ONE, 'speed', (40, 26, 46), (56, 38, 64))]
    return [(ONE, 'bedroom', (520, 900))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['t0'], g[1]['words'][8][0]],
            lambda: [g[0]['words'][5][0], g[1]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][4][0], g[2]['words'][2][0]],
            lambda: [g[1]['words'][3][0], g[2]['t0']],
            lambda: [g[0]['words'][6][0], g[1]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['words'][2][0]],
            lambda: [g[0]['t0'], g[0]['words'][2][0]],
            lambda: [g[0]['words'][5][0], g[1]['words'][3][0], g[2]['words'][1][0]]][i]()

def sheet(d, x0, y0, x1, y1, filled, green=0.0, checks=0.0, ring=0.0, smiley=0.0, typed=None, t=0):
    """Spreadsheet on a screen: `filled` of the ROWS*COLS cells hold numbers (row by row); green tints them done;
    checks puts ticks down the last column; ring circles the last cell; smiley draws a :) in it; typed = (text, k) types into a yellow row."""
    rrect(d, x0, y0, x1, y1, r=6, fill=CELL, w=0, outline=None)
    hh = (y1 - y0) / (ROWS + (3.2 if typed else 1.6)); cw = (x1 - x0) / COLS
    rrect(d, x0, y0, x1, y0 + hh, r=4, fill=HEAD, w=0, outline=None)
    for k in range(COLS): ctext(d, x0 + cw * (k + 0.5), y0 + hh / 2, 'ABCDE'[k], hh * 0.5, WHITE)
    n = int(filled * ROWS * COLS + 0.001)
    for r in range(ROWS):
        for k in range(COLS):
            cx0, cy0 = x0 + cw * k, y0 + hh * (r + 1)
            idx = r * COLS + k
            if idx < n:
                if green > 0: d.rectangle([P(cx0), P(cy0), P(cx0 + cw), P(cy0 + hh)], fill=GREEN + (int(160 * min(1, green)),))
                if idx == ROWS * COLS - 1 and smiley > 0.05: continue
                bw = cw * (0.35 + 0.4 * ((idx * 37) % 7) / 7)  # a 'number': a short dark bar
                rrect(d, cx0 + cw * 0.12, cy0 + hh * 0.38, cx0 + cw * 0.12 + bw, cy0 + hh * 0.62, r=3, fill=(70, 80, 96), w=0, outline=None)
    for r in range(ROWS + 1): line(d, [(x0, y0 + hh * (r + 1)), (x1, y0 + hh * (r + 1))], 2, (170, 176, 190))
    for k in range(1, COLS): line(d, [(x0 + cw * k, y0 + hh), (x0 + cw * k, y0 + hh * (ROWS + 1))], 2, (170, 176, 190))
    lx, ly = x0 + cw * (COLS - 0.5), y0 + hh * (ROWS + 0.5)
    if checks > 0.05:
        for r in range(ROWS - 1):
            k_ = min(1, max(0, checks * ROWS - r))
            if k_ > 0.05:
                cx, cy = x0 + cw * (COLS - 0.25), y0 + hh * (r + 1.5)
                line(d, [(cx - hh * 0.22 * k_, cy), (cx - hh * 0.05, cy + hh * 0.2 * k_), (cx + hh * 0.28 * k_, cy - hh * 0.22 * k_)], max(3, hh * 0.09), (40, 150, 60))
    if smiley > 0.05:
        r_ = hh * 0.34 * smiley
        circ(d, lx, ly, r_, fill=YEL, w=max(2, hh * 0.05))
        for sx in (-0.35, 0.35): circ(d, lx + sx * r_, ly - 0.25 * r_, r_ * 0.11, fill=INK, outline=None, w=0)
        d.arc([P(lx - r_ * 0.55), P(ly - r_ * 0.4), P(lx + r_ * 0.55), P(ly + r_ * 0.55)], 20, 160, fill=INK, width=P(max(2, hh * 0.05)))
    if ring > 0.05:
        rr = hh * 0.95 * ring
        d.ellipse([P(lx - rr * 1.3), P(ly - rr), P(lx + rr * 1.3), P(ly + rr)], outline=RED, width=P(max(4, hh * 0.1)))
    if typed:
        s, k_ = typed
        ty = y0 + hh * (ROWS + 1) + 4
        rrect(d, x0, ty, x1, y1, r=4, fill=(255, 240, 150), w=0, outline=None)
        shown = s[:int(len(s) * min(1, k_))] + ('|' if int(t * 3) % 2 == 0 else '')
        for j, l in enumerate(c.wrap(shown, 64, x1 - x0 - 40)):
            ctext(d, x0 + 20, ty + 52 + j * 76, l, 64, INK, anchor='lm')

def monitor(d, x0, y0, x1, y1, stand=True, **kw):
    if stand:
        cx = (x0 + x1) / 2
        rrect(d, cx - 26, y1 - 10, cx + 26, y1 + 70, r=4, fill=(60, 64, 78), w=6)
        rrect(d, cx - 90, y1 + 62, cx + 90, y1 + 84, r=8, fill=(60, 64, 78), w=6)
    rrect(d, x0, y0, x1, y1, r=18, fill=(40, 44, 58), w=8)
    sheet(d, x0 + 18, y0 + 18, x1 - 18, y1 - 18, **kw)

def desk(d, y=1384):
    """Her desk in the foreground, right side of the frame."""
    for lx in (500, 1030): rrect(d, lx, y + 30, lx + 26, y + 330, r=4, fill=(150, 98, 60), w=6)
    rrect(d, 450, y, 1100, y + 44, r=8, fill=(214, 150, 92), w=8)

def note(d, x, y, k, words=0.0, size=1.0):
    if k <= 0.05: return
    s = 92 * k * size
    c.poly(d, [(x - s, y - s), (x + s, y - s + 6), (x + s - 4, y + s), (x - s + 4, y + s - 4)], NOTE, 6)
    for j, w_ in enumerate(['WHO', 'ARE', 'YOU?']):
        if words > j / 3: ctext(d, x, y - s * 0.55 + j * s * 0.55, w_, 42 * k * size, (40, 70, 170))

def frame_photo(d, k, t):
    """Walt's framed retirement photo: banner, Walt with a cake, a party hat. The only Walt we see in part 1."""
    if k <= 0.05: return
    cx, cy = 540, 870
    w, h = 330 * k, 380 * k
    rrect(d, cx - w - 30 * k, cy - h - 30 * k, cx + w + 30 * k, cy + h + 30 * k, r=10, fill=(180, 130, 70), w=8)
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=4, fill=(250, 236, 210), w=6)
    for j in range(7):  # bunting
        bx = cx - w + 30 * k + j * (2 * w - 60 * k) / 6
        c.poly(d, [(bx - 22 * k, cy - h + 20 * k), (bx + 22 * k, cy - h + 20 * k), (bx, cy - h + 60 * k)], [RED, YEL, (60, 150, 220)][j % 3], 3)
    ctext(d, cx, cy - h + 100 * k, 'HAPPY RETIREMENT', 46 * k, RED, stroke=1, sc=INK)
    ctext(d, cx, cy - h + 152 * k, 'WALT!', 54 * k, RED, stroke=1, sc=INK)
    p = c.cast(d, 'walt', cx, cy + h - 30 * k, s=0.82 * k, la=-62, ra=62, face='big', t=0)
    hx, hy = p['head']  # party hat
    c.poly(d, [(hx - 34 * k, hy - 62 * k), (hx + 34 * k, hy - 62 * k), (hx, hy - 150 * k)], (60, 150, 220), 5)
    cx2 = (p['lh'][0] + p['rh'][0]) / 2; cy2 = min(p['lh'][1], p['rh'][1])  # cake held up in both hands
    rrect(d, cx2 - 70 * k, cy2 - 20 * k, cx2 + 70 * k, cy2 + 40 * k, r=10, fill=(250, 200, 220), w=6)
    line(d, [(cx2, cy2 - 20 * k), (cx2, cy2 - 52 * k)], 8 * k, (90, 140, 230))
    if int(t * 6) % 2 == 0: circ(d, cx2, cy2 - 60 * k, 8 * k, fill=(255, 180, 40), outline=None, w=0)

def laptop(d, x0, y0, x1, y1, on, t):
    """Her laptop at home: the work account panel; status turns green 'LOGGED IN' when on."""
    rrect(d, x0, y0, x1, y1, r=16, fill=(50, 54, 66), w=8)
    sx0, sy0, sx1, sy1 = x0 + 20, y0 + 20, x1 - 20, y1 - 20
    rrect(d, sx0, sy0, sx1, sy1, r=6, fill=(232, 240, 248), w=0, outline=None)
    rrect(d, sx0, sy0, sx1, sy0 + 64, r=6, fill=HEAD, w=0, outline=None)
    ctext(d, (sx0 + sx1) / 2, sy0 + 32, 'WORK ACCOUNT', 36, WHITE)
    circ(d, sx0 + 60, sy0 + 140, 34, fill=(200, 205, 215), w=5)  # avatar
    ctext(d, sx0 + 110, sy0 + 124, 'PRIYA', 38, INK, anchor='lm')
    col = (40, 190, 80) if on else (150, 150, 160)
    if on and int(t * 3) % 2 == 0: circ(d, sx0 + 128, sy0 + 222, 26, fill=(40, 190, 80, 90), outline=None, w=0)
    circ(d, sx0 + 128, sy0 + 222, 15, fill=col, outline=None, w=0)
    ctext(d, sx0 + 160, sy0 + 222, 'LOGGED IN' if on else 'OFFLINE', 40, col if on else (120, 120, 130), anchor='lm')
    c.poly(d, [(x0 - 40, y1), (x1 + 40, y1), (x1 + 80, y1 + 46), (x0 - 80, y1 + 46)], (170, 174, 186), 7)  # keyboard base

def scene(d, i, t, T):
    g, pp, f, M = T['segs'], pops(i, T), face(T, t), c.MAP
    if i == 0:
        walk = min(1, t / 1.4)
        sw = math.sin(t * 14) * 22 if walk < 1 else 0
        typing = walk >= 1 and t < g[1]['words'][8][0]
        fill = 0.5 * min(1, max(0, (t - 1.2) / max(0.1, g[1]['words'][8][0] - 1.2)))
        desk(d)
        monitor(d, 560, 1010, 1000, 1290, filled=fill, t=t)
        p = c.cast(d, 'priya', 200 + 180 * walk, 1660, s=1.25, la=-12 - sw if not typing else -60 + 8 * math.sin(t * 20),
                   ra=12 + sw if not typing else -70 - 8 * math.sin(t * 20 + 1), ll=-6 + sw, rl=6 - sw, look=1, face=f, t=t)
        sign(d, 880, 900, '50%', min(1, pop(t, pp[1])), 70)
    elif i == 1:
        k_done = min(1, max(0, (t - g[0]['t0']) / max(0.1, pp[0] - g[0]['t0'])))
        p = c.cast(d, 'priya', 300, 960, s=0.95, la=-30, ra=55, look=1, face=f, t=t)
        mx, my = p['rh']; rrect(d, mx - 6, my - 34, mx + 34, my + 14, r=6, fill=WHITE, w=6)  # coffee mug in her hand
        monitor(d, 110, 1090, 970, 1660, stand=False, filled=0.5 + 0.5 * k_done, green=pop(t, pp[0]), t=t)
        starburst(d, 780, 520, min(1, pop(t, pp[0])), 'DONE?!')
        if t > pp[1]:
            k = min(1.2, pop(t, pp[1]))
            line(d, [(640, 820 - 0 * k), (720, 900), (880, 700 - 40 * (k - 1))], 34 * k, (40, 170, 70))
    elif i == 2:
        monitor(d, 70, 430, 1010, 1260, stand=False, filled=1, green=1, checks=min(1, max(0, (t - pp[0]) / 1.0)),
                ring=min(1, pop(t, pp[1])), smiley=min(1, pop(t, pp[2], 0.4)), t=t)
        c.cast(d, 'priya', 830, 1700, s=0.95, la=-20, ra=-150, look=-1, face=f, t=t)  # hand on chin
        if t > pp[2]: starburst(d, 300, 1450, min(1, pop(t, pp[2])) * 0.8, ':)')
    elif i == 3:
        desk(d)
        stick = pp[0]
        monitor(d, 560, 1010, 1000, 1290, filled=1, green=1, smiley=1, t=t)
        reach = 0 < t - stick + 0.6 < 1.0
        p = c.cast(d, 'priya', 400, 1660, s=1.25, la=-20, ra=-115 if reach else 20, look=1, face=f, t=t)
        note(d, 880, 1110, min(1, pop(t, stick)), words=min(1, max(0, (t - pp[1]) / 0.6)) if t > pp[1] else 0, size=0.95)
    elif i == 4:
        wt = g[1]['words'][0]; w2 = g[2]
        typed = 'WALT.' if t < w2['t0'] else 'WALT. I HAD THIS DESK FIRST.'
        k = 0
        if t >= wt[0]: k = min(1, (t - wt[0]) / max(0.2, wt[1] - wt[0]))
        if t >= w2['t0']:  # the second line types as it is spoken
            k = 5 / 28 + (23 / 28) * min(1, (t - w2['t0']) / max(0.2, w2['t1'] - w2['t0']))
        monitor(d, 60, 470, 1020, 1290, stand=False, filled=1, green=1, typed=(typed, k) if t >= wt[0] - 0.05 else ('', 0), t=t)
        note(d, 985, 495, 1, words=1, size=0.55)
        c.cast(d, 'priya', 260, 1700, s=1.0, la=-40, ra=40, look=1, face=f, t=t)
        starburst(d, 790, 1450, min(1, pop(t, pp[0])) * 0.75, 'CLACK!')
    elif i == 5:
        pale = t > pp[1]
        c.cast(d, 'priya', 290, 1660, s=1.2, la=-30, ra=-120, look=1, face=f, t=t)
        k = c.cast(d, 'dave', 790, 1660, s=1.2, la=-12 if not pale else -150, ra=12, look=-1, face='scared' if pale else 'smile', t=t)
        if pale:  # sweat drops and a GULP
            hx, hy = k['head']
            for j, (dx, dy) in enumerate(((-120, -40), (115, -70), (130, 10))):
                yy = hy + dy + ((t * 120 + j * 40) % 60)
                c.poly(d, [(hx + dx, yy - 22), (hx + dx + 13, yy + 6), (hx + dx - 13, yy + 6)], (120, 190, 250), 4)
                circ(d, hx + dx, yy + 8, 13, fill=(120, 190, 250), w=4)
            starburst(d, 780, 760, min(1, pop(t, pp[1])) * 0.8, 'GULP!')
        else:
            ctext(d, 540, 820, '?', 120 * min(1, pop(t, pp[0])), RED, stroke=4, sc=INK)
    elif i == 6:
        frame_photo(d, min(1, pop(t, pp[0], 0.4)), t)
        sign(d, 540, 1370, '2 YEARS AGO', min(1, pop(t, pp[1])), 62, INK, YEL)
        c.cast(d, 'priya', 220, 1700, s=0.95, la=-150, ra=20, look=1, face=f, t=t)  # hand up to whisper
    else:
        on = t > pp[1]
        c.cast(d, 'priya', 200, 1680, s=1.15, la=-20, ra=-100, look=1, face=f, t=t, pj=True)
        laptop(d, 360, 1090, 960, 1470, on, t)
        sign(d, 680, 790, '11:52 PM', min(1, pop(t, pp[2])), 74, INK, (255, 80, 80))

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .9), (2, .95), (3, .9), (4, .95), (5, .9), (6, .8), (7, .6), (7, .99)])
