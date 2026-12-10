"""The HOA President Stole My Packages, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4
PART, HOOK, END_CARD, END_Y = 1, ['SHE STOLE MY', 'PACKAGES'], 'FOLLOW FOR PART 2', 760
SCENES = [
    [('annoyed', 'My packages started disappearing.'), ('annoyed', 'Three in one week.')],
    [('determined', 'So I checked my doorbell camera.')],
    [('shocked', 'It was my neighbor Karen,'), ('shocked', 'the HOA president.')],
    [('annoyed', 'She walked up in broad daylight,'), ('annoyed', 'took my box and waved at the camera.')],
    [('frustrated', 'I reported her to the HOA.'), ('frustrated', 'The HOA is Karen.'), ('frustrated', 'She fined me $50 for false accusations.')],
    [('gasps', 'And the next morning I saw my missing package'), ('gasps', 'sitting on her porch.')],
    [('smug', 'She smiled and said,'), ('smug', '"Prove it."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
KAREN = dict(skin=(246, 222, 204), hair='bun', hair_col=(232, 204, 120), shirt=(240, 130, 170), bottom='pants', bottom_col=(240, 240, 236),
             clip=None, pearls=True, specs=False)  # a one-off: Karen, the HOA president
CAM = (90, 110, 120, 110)
BOX, TAPE = (196, 150, 96), (220, 190, 140)

def panels(i, t, T):
    if i == 0: return [(ONE, 'porch_dawn', (540, 1000))]
    if i == 1: return [(ONE, 'speed', (230, 220, 200), (240, 232, 214))]
    if i in (2, 3): return [(ONE, 'porch_dawn', (540, 1000), CAM)]
    if i == 4: return [(ONE, 'speed', (200, 214, 230), (214, 226, 240))]
    if i == 5: return [(ONE, 'porch_dawn', (540, 1000))]
    return [(ONE, 'speed', (240, 200, 214), (250, 214, 226))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0']],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0']],
            lambda: [g[1]['words'][2][0], g[1]['words'][4][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['words'][3][0]],
            lambda: [g[1]['t0']],
            lambda: [g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[0], 'beep')], 4: lambda: [(pp[2], 'beep')], 6: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

# ---------- props ----------
def box(d, x, y, s=1.0, label='MIA'):
    """A cardboard parcel with tape and a shipping label."""
    rrect(d, x - 120 * s, y - 160 * s, x + 120 * s, y, r=6, fill=BOX, w=7)
    line(d, [(x, y - 160 * s), (x, y)], 18 * s, TAPE)
    rrect(d, x + 20 * s, y - 120 * s, x + 105 * s, y - 60 * s, r=4, fill=WHITE, w=4)
    ctext(d, x + 62 * s, y - 90 * s, label, int(26 * s), INK)

def phone(d, x0, y0, x1, y1, t, live=False):
    """Her phone showing the doorbell-camera app."""
    rrect(d, x0 - 30, y0 - 60, x1 + 30, y1 + 70, r=50, fill=(30, 30, 36), w=8)
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(60, 74, 84))
    d.rectangle([P(x0), P(y0), P(x1), P(y0 + 90)], fill=(40, 120, 200))
    ctext(d, (x0 + x1) / 2, y0 + 45, 'FRONT DOOR CAM', 40, WHITE)
    if live:
        if int(t * 2) % 2: circ(d, x0 + 50, y0 + 140, 14, fill=RED, outline=None, w=0)
        ctext(d, x0 + 80, y0 + 140, 'MOTION: 2:14 PM', 34, WHITE, anchor='lm')
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 60
        c.poly(d, [(cx - 50, cy - 70), (cx + 70, cy), (cx - 50, cy + 70)], (220, 230, 240), 6)

def cam_frame(d, t, stamp='2:14 PM'):
    """Doorbell-camera overlay: rounded vignette edges, REC dot, timestamp."""
    for k in range(4): rrect(d, 26 + k * 10, 60 + k * 10, 1054 - k * 10, 1860 - k * 10, r=120, fill=None, outline=(20, 20, 24), w=18)
    if int(t * 2) % 2: circ(d, 110, 360, 16, fill=RED, outline=None, w=0)
    ctext(d, 140, 360, 'REC', 40, WHITE, anchor='lm', stroke=4)
    ctext(d, 960, 360, stamp, 40, WHITE, anchor='rm', stroke=4)

def notice(d, k):
    """The HOA fine letter."""
    if k <= 0.05: return
    w, h = 380 * k, 440 * k
    rrect(d, 540 - w, 1000 - h, 540 + w, 1000 + h, r=8, fill=(252, 250, 244), w=8)
    ctext(d, 540, 1000 - h + 80 * k, 'HOA NOTICE', int(64 * k), INK)
    ctext(d, 540, 1000 - h + 200 * k, 'FINE: $50', int(80 * k), RED)
    ctext(d, 540, 1000 - h + 300 * k, 'REASON:', int(40 * k), INK)
    ctext(d, 540, 1000 - h + 360 * k, '"FALSE ACCUSATIONS"', int(40 * k), INK)
    ctext(d, 540, 1000 + h - 120 * k, '- KAREN, PRESIDENT', int(36 * k), (80, 80, 90))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # an empty doormat; she's had enough
        rrect(d, 360, 1720, 720, 1780, r=6, fill=(180, 60, 50), w=6)
        c.cast(d, 'mia', 540, 1730, s=1.2, la=-60, ra=-60, look=0, face='annoyed', t=t)
        if t > pp[0]:
            sign(d, 780, 760, '3 GONE', min(1, pop(t, pp[0])), 64, RED, WHITE)
    elif i == 1:
        # she opens the doorbell app
        phone(d, 260, 420, 820, 1400, t, live=t > pp[0])
        c.cast(d, 'mia', 540, 1850, s=1.2, la=-20, ra=-20, look=0, face='flat', t=t)
    elif i == 2:
        # doorbell footage: Karen strolls up; her name badge reads HOA PRESIDENT
        go = min(1, t / 1.5)
        c.girl(d, 200 + 300 * go, 1740, s=1.2, la=-20, ra=-20, look=1, face='smile', t=t, **KAREN)
        box(d, 640, 1760, 0.8)
        if t > pp[0]: sign(d, 760, 760, 'KAREN', min(1, pop(t, pp[0])), 60, YEL, INK)
        if t > pp[1]: sign(d, 540, 900, 'HOA PRESIDENT', min(1, pop(t, pp[1])), 50, (60, 120, 200), WHITE)
        cam_frame(d, t)
    elif i == 3:
        # she picks up the box... and waves straight at the camera
        held = t > pp[0]
        p = c.girl(d, 500, 1740, s=1.2, la=-30, ra=150 if t > pp[1] else -20, look=0, face='smug' if t > pp[1] else 'smile', t=t, **KAREN)
        if held: box(d, p['lh'][0] - 20, p['lh'][1] + 110, 0.7)
        else: box(d, 640, 1760, 0.8)
        if t > pp[1]: starburst(d, 840, 900, min(1, pop(t, pp[1])) * 0.6, 'HI!')
        cam_frame(d, t)
    elif i == 4:
        # the HOA "investigation": a fine, signed by Karen
        notice(d, min(1, pop(t, pp[2], 0.4)) if t > pp[2] - 0.3 else 0)
        if pp[1] <= t < pp[2] - 0.3: sign(d, 540, 900, 'HOA = KAREN', min(1, pop(t, pp[1])), 70, RED, WHITE)
        c.cast(d, 'mia', 760, 1850, s=1.1, la=-60, ra=-60, look=0, face='annoyed', t=t)
    elif i == 5:
        # next morning: her missing box, on Karen's porch
        rrect(d, 560, 1300, 1000, 1360, r=6, fill=(170, 120, 80), w=6)  # Karen's porch step
        box(d, 800, 1300, 0.9)
        if t > pp[0]: starburst(d, 820, 980, min(1, pop(t, pp[0])) * 0.6, 'MY BOX!')
        c.cast(d, 'mia', 280, 1800, s=1.2, la=-20, ra=60, look=1, face='o', t=t)
    else:
        # Karen, close up: "Prove it."
        c.girl(d, 540, 1850, s=1.9, la=-20, ra=-20, look=0, face='smug', t=t, **KAREN)
        if t > pp[0]: sign(d, 540, 560, 'PROVE IT.', min(1, pop(t, pp[0])), 80, INK, YEL)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .9), (1, .9), (2, .9), (3, .9), (4, .5), (4, .95), (5, .9), (6, .5), (6, .97)])
