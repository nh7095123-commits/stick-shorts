"""The Footprints in the Snow, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['FOOTPRINTS', 'BUT NO ONE THERE'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('nervous', "Every morning this week, there's been a line of footprints in the snow."), ('nervous', 'From the street, to my front door.')],
    [('creeped out', 'None going back.'), ('creeped out', 'And I live alone.')],
    [('determined', 'So last night, I shoveled the whole path at midnight.'), ('determined', 'And I checked my doorbell camera.')],
    [('dramatic whisper', 'At 4:12 AM, new footprints started to appear in the snow.'), ('dramatic whisper', 'One. By one.')],
    [('scared', 'Nobody was there.'), ('scared', 'They walked right up to my door.'), ('scared', 'And stopped.')],
    [('gasps', 'Then my doorbell rang.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT, CAM, DAWN = (8, 12, 40, 150), (20, 40, 60, 110), (255, 220, 190, 30)
PRINT = (38, 46, 70)
COAT, COATP = (176, 64, 56), (60, 60, 80)
N = 13  # prints from the street to the porch step

def panels(i, t, T):
    if i == 0: return [(ONE, 'snow_house_night', (540, 1200), CAM)]
    if i == 5: return [(TOP, 'snow_house_night', (560, 1000), None, 1.6), (BOT, 'bedroom', (540, 1100), NIGHT)]
    if i == 1: return [(ONE, 'snow_house_night', (540, 1200), DAWN)]
    if i == 2: return [(ONE, 'snow_house_night', (540, 1200), NIGHT)]
    return [(ONE, 'snow_house_night', (540, 1200), CAM)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][9][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['words'][3][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][3][0], g[1]['t0'], g[1]['words'][2][0]],
            lambda: [g[0]['t0'], g[2]['words'][1][0]],
            lambda: [g[0]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {3: lambda: [(p, 'step') for p in pp], 4: lambda: [(pp[1], 'step')], 5: lambda: [(pp[0], 'beep')]}.get(i, list)()

# ---------- props ----------
def footprint(d, x, y, s, left):
    """One dark boot print seen at an angle on the snow: a sole and a heel, toe pointing up the screen (away from us)."""
    dx = -4 * s if left else 4 * s
    rrect(d, x - 20 * s + dx, y - 34 * s, x + 20 * s + dx, y + 4 * s, r=18 * s, fill=PRINT, outline=None, w=0)  # sole, wide toe
    rrect(d, x - 15 * s, y + 9 * s, x + 15 * s, y + 30 * s, r=8 * s, fill=PRINT, outline=None, w=0)  # square boot heel

def trail(d, m, k, last_pop=1.0, y0=1860, y1=1120, xc=540):
    """The first k prints of the trail from the street (bottom) to the porch step at (xc, y1), mapped through panel m."""
    for j in range(min(k, N)):
        u = (j / (N - 1)) ** 0.85
        s = (1.7 * (1 - u) + 0.5 * u) * (last_pop if j == k - 1 else 1)
        if s < 0.05: continue
        x, y = c.MAP[m](xc + (-30 if j % 2 == 0 else 30) * (1.7 * (1 - u) + 0.5 * u), y0 + (y1 - y0) * u)
        footprint(d, x, y, s, j % 2 == 0)

def cam_frame(d, box, t_global, label='DOORBELL CAM'):
    """Corner brackets, REC timer and label: this panel is the doorbell camera's feed."""
    x0, y0, x1, y1 = box[0] + 30, box[1] + 30, box[2] - 30, box[3] - 30
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        line(d, [(cx, cy + 70 * sy), (cx, cy), (cx + 70 * sx, cy)], 8, WHITE)
    c.rec(d, x0 + 30, y1 - 50, t_global, start=(4, 12, 0))
    ctext(d, x1 - 20, y1 - 50, label, 30, WHITE, anchor='rm')

def phone(d, hand, glow=True):
    x, y = hand
    if glow: circ(d, x, y - 40, 70, fill=(160, 200, 255, 60), outline=None, w=0)
    rrect(d, x - 34, y - 100, x + 34, y + 10, r=10, fill=(30, 30, 36), w=6)
    d.rectangle([P(x - 24), P(y - 88), P(x + 24), P(y - 6)], fill=(170, 200, 240))

def shovel(d, hand, k):
    x, y = hand
    bx, by = x + 90, y + 170 - 40 * k
    line(d, [(x, y), (bx, by)], 14, (120, 84, 50))
    c.poly(d, [(bx - 50, by), (bx + 50, by), (bx + 40, by + 60), (bx - 40, by + 60)], (90, 110, 150), 6)

def doorbell(d, x, y, k=1, lit=False, t=0, s=1.0):
    k *= s
    rrect(d, x - 60 * k, y - 110 * k, x + 60 * k, y + 110 * k, r=26 * k, fill=(40, 44, 52), w=8 * k)
    circ(d, x, y - 50 * k, 30 * k, fill=(20, 22, 26), w=5 * k)  # the camera lens
    circ(d, x, y - 50 * k, 10 * k, fill=(80, 140, 220), outline=None, w=0)
    glow = lit and int(t * 6) % 2 == 0
    if lit: circ(d, x, y + 50 * k, 70 * k, fill=(120, 200, 255, 90), outline=None, w=0)
    circ(d, x, y + 50 * k, 38 * k, fill=(120, 200, 255) if glow else (200, 210, 220), w=6 * k)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    tg = T['start'] + t
    if i == 0:
        # sound-off hook: the doorbell camera feed, prints appearing one by one with nobody there (below the hook card)
        step = T['dur'] * 0.85 / (N - 4)
        k = 4 + int(t / step)  # frame one already shows a trail with nobody making it
        trail(d, 0, k, min(1, pop(t, (k - 4) * step)) if k > 4 else 1)
        cam_frame(d, ONE, tg)
    elif i == 1:
        # morning: the full trail up to the door, and no trail back; Mia peeks out of the door
        trail(d, 0, N)
        x, y = c.MAP[0](540, 1100)
        c.cast(d, 'mia', x, y, s=0.62, la=-20, ra=-40, look=0, face=f, t=t, pj=True)
        if t > pp[0]: sign(d, 540, 470, 'NONE GOING BACK', min(1, pop(t, pp[0])), 58, RED, WHITE)
        if t > pp[1]: sign(d, 270, 1450, 'I LIVE ALONE', min(1, pop(t, pp[1])), 50, YEL, INK)
    elif i == 2:
        # midnight: Mia in her coat shovels the path clean; the doorbell camera switches on
        k = (math.sin(t * 5) + 1) / 2
        p = c.cast(d, 'mia', 380, 1720, s=1.2, la=-30, ra=30 + 30 * k, look=1, lean=10 * k, face=f, t=t, shirt=COAT, bottom='pants', bottom_col=COATP)
        shovel(d, p['rh'], k)
        if t > pp[1]:
            x, y = c.MAP[0](640, 930)
            doorbell(d, x, y, min(1, pop(t, pp[1])), s=0.45)
            sign(d, 760, 640, 'CAMERA ON', min(1, pop(t, pp[1])), 52, RED, WHITE)
    elif i == 3:
        # the feed at 4:12: an empty clean yard, then prints start to appear, one, by one
        if t > pp[0]:
            k = 1 + (t > pp[1]) + (t > pp[2]) + max(0, int((t - pp[2] - 0.6) / 0.5))
            k = min(k, 7)
            last = [pp[0], pp[1], pp[2]][k - 1] if k <= 3 else pp[2] + 0.6 + (k - 4) * 0.5
            trail(d, 0, k, min(1, pop(t, last)))
        cam_frame(d, ONE, tg)
    elif i == 4:
        # the prints keep coming, all the way to the porch, and stop; nobody there
        k = min(N - 1, 7 + int(t / 0.5))
        if t > pp[1]: k = N
        trail(d, 0, k, min(1, pop(t, pp[1])) if k == N else min(1, pop(t, (k - 7) * 0.5)))
        cam_frame(d, ONE, tg)
        if t > pp[0]: sign(d, 540, 640, 'NOBODY THERE', min(1, pop(t, pp[0])), 58, RED, WHITE)
    else:
        # top: the doorbell lights up; bottom: Mia in bed, frozen, phone in hand
        x, y = c.MAP[0](640, 940)
        doorbell(d, x + 30, y, lit=t > pp[0], t=t, s=0.6)
        for dx, left in ((-30, True), (30, False)):  # the last two prints, side by side on the step
            px, py = c.MAP[0](540 + dx, 1125); footprint(d, px, py, 0.8, left)
        if t > pp[0]: starburst(d, 330, 560, min(1, pop(t, pp[0])) * 0.85, 'DING!')
        p = c.cast(d, 'mia', 540, 1830, s=1.15, la=-20, ra=-50, look=0, face='scared' if t > pp[0] else f, t=t, pj=True)
        phone(d, p['rh'], glow=False)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .1), (0, .9), (1, .9), (2, .9), (3, .3), (3, .9), (4, .9), (5, .5), (5, .98)])
