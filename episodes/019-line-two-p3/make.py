"""The Caller on Line Two, Part 3 (comic style). Usage: make.py preview | render [--force]
Studio props come from Part 1's make.py, Studio B props from Part 2's. No new backgrounds: studio_b tinted to night, radio_night, radio_hall."""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('s2', os.path.join(HERE, '..', '019-line-two-p2', 'make.py'))
s2 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(s2)  # Part 2's Studio B props (it loads Part 1's as s2.s1)
s1 = s2.s1

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the comment card
PART, HOOK, END_CARD, END_Y = 3, ['THE CALLER', 'WAS ME'], 'WOULD YOU OPEN IT?', 1640
HOOK_Y = 1480  # over the desk front: Mia's face and the wall bubble above stay visible
SCENES = [
    [('dramatic whisper', 'So someone kept calling my radio show'), ('dramatic whisper', 'from a studio locked since 1987,')],
    [('dramatic whisper', 'and the notebook by the phone was in my own handwriting.')],
    [('nervous', "The last page had tonight's date."), ('nervous', '"3:15. Call her.'), ('nervous', 'Tell her not to open the door."')],
    [('creeped out', 'So at 3:15, I sat in Studio B'), ('creeped out', 'and picked up the old phone.')],
    [('gasps', 'It dialled by itself.')],
    [('gasps', 'Through the wall, I heard myself say,'), ('gasps', '"You\'re on the air."')],
    [('nervous', 'So I read her the notebook.'), ('nervous', 'Every word.')],
    [('dramatic whisper', 'At 3:40, someone knocked.'), ('scared', 'On the door of Studio B.')],
]
ONE, TOP, BOT = s1.ONE, s1.TOP, s1.BOT
NIGHT = (10, 16, 46, 150)       # Studio B at 3 AM: the morning light from Part 2 tinted to night
BDESK = 1155                     # top of Studio B's desk
BMIA = (400, 1470, 1.9)          # Mia sitting behind Studio B's desk (no headphones: she isn't on air in here)
RPHONE = s2.RPHONE

def panels(i, t, T):
    if i == 0: return [(ONE, 'studio_b', (540, 960), NIGHT, 1.05)]
    if i in (1, 2): return [(ONE, 'studio_b', (600, 1150), NIGHT, 1.6)]
    if i == 3: return [(ONE, 'studio_b', (540, 960), NIGHT, 1.05)]
    if i == 4: return [(ONE, 'studio_b', (700, 1050), NIGHT, 1.8)]
    if i in (5, 6): return [(TOP, 'studio_b', (540, 860), NIGHT, 1.0), (BOT, 'radio_night', (540, 1000), None, 1.0)]
    return [(TOP, 'studio_b', (540, 860), NIGHT, 1.0), (BOT, 'radio_hall', (700, 880), (10, 14, 40, 90), 1.0)]

def pops(i, T):
    g = T['segs']
    return [lambda: [0.05, g[1]['words'][0][0]],
            lambda: [g[0]['words'][2][0], g[0]['words'][10][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][0][0], g[2]['words'][0][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][1][0]],
            lambda: [g[0]['words'][1][0], g[0]['words'][2][0]],
            lambda: [g[0]['words'][2][0], g[0]['words'][5][0], g[1]['words'][0][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][0][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][2][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 1: return [(pp[0], 'whoosh')]
    if i == 3: return [(pp[1], 'creak')]
    if i == 4: return [(pp[0] + 0.12 * k, 'step') for k in range(6)]
    if i == 5: return [(pp[2], 'beep')]
    if i == 6: return [(pp[1] + 0.3, 'splash')]
    if i == 7: return [(pp[0] + 0.28 * k, 'step') for k in range(3)] + [(pp[1] + 0.28 * k, 'step') for k in range(3)]
    return []

# ---------- props ----------
scale = s1.scale

def handset(d, x, y, s, ang=0):
    """The old black handset, centred at x, y, tilted ang degrees."""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    R = lambda dx, dy: (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    c.poly(d, [R(-16 * s, -62 * s), R(16 * s, -62 * s), R(16 * s, 62 * s), R(-16 * s, 62 * s)], (40, 38, 42), 5 * s)
    for yy in (-60, 60):
        cx, cy = R(0, yy * s); circ(d, cx, cy, 24 * s, fill=(40, 38, 42), w=5 * s)

def sitting(d, M, t, f, box, look=0, la=-10, ra=12, held=False, book=False):
    """Mia behind Studio B's desk, cut off at its top. held: the old handset at her right ear; book: the notebook in her left hand."""
    sc = scale(M); x, y = M(BMIA[0], BMIA[1]); s = BMIA[2] * sc
    top = M(0, BDESK)[1]
    def body(ld):
        p = c.cast(ld, 'mia', x, y, s=s, look=look, face=f, t=t, la=la, ra=150 if held else ra)
        if held:
            hx, hy = p['rh']; handset(ld, hx + 4 * s, hy - 10 * s, s * 0.95, ang=-8)
        return p
    p = s1.clipped(d, (box[0], box[1], box[2], min(box[3], top)), body)
    s1.clipped(d, box, lambda ld: ld.rectangle([P(M(0, BDESK)[0]), P(M(0, BDESK - 6)[1]), P(M(1080, 0)[0]), P(M(0, BDESK + 12)[1])], fill=(170, 140, 104)))
    if held:  # coiled cord from the handset down to the phone
        hx, hy = p['rh']; px, py = M(RPHONE[0] - 60, RPHONE[1] - 30)
        pts = [(hx, hy + 50 * s)] + [(hx + (px - hx) * u + 7 * s * math.sin(u * 40), hy + 50 * s + (py - hy - 50 * s) * u) for u in [k / 14 for k in range(1, 15)]]
        s1.clipped(d, box, lambda ld: line(ld, pts, 4 * s, INK))
    return p

def cradle(d, M, box, k=1.0, lifted=True):
    """Rotary phone; lifted: no handset on top (it's in Mia's hand)."""
    def draw(ld):
        if lifted:  # draw the body only: rotary() without the handset bar
            sc = scale(M) * k; bx, by = M(*RPHONE)
            c.poly(ld, [(bx - 95 * sc, by), (bx - 70 * sc, by - 90 * sc), (bx + 70 * sc, by - 90 * sc), (bx + 95 * sc, by)], (40, 38, 42), 6 * sc)
            circ(ld, bx, by - 48 * sc, 40 * sc, fill=(210, 204, 190), w=5 * sc)
            for j in range(10):
                a = math.radians(-60 + j * 28); circ(ld, bx + 28 * sc * math.cos(a), by - 48 * sc + 28 * sc * math.sin(a), 6 * sc, fill=(40, 38, 42), outline=None, w=0)
            for sx in (-1, 1): rrect(ld, bx + sx * 50 * sc - 12 * sc, by - 104 * sc, bx + sx * 50 * sc + 12 * sc, by - 88 * sc, r=4 * sc, fill=(40, 38, 42), w=4 * sc)
        else:
            s2.rotary(ld, M, off_hook=False, k=k)
    s1.clipped(d, box, draw)

def page(d, x0, y0, x1, y1, lines, shown, size, under=-1):
    """One notebook page, close: lined paper, purple handwriting appearing line by line (shown: lines visible, may be fractional)."""
    c.poly(d, [(x0 + 14, y0 + 10), (x1 + 14, y0 + 10), (x1 + 14, y1 + 12), (x0 + 14, y1 + 12)], (46, 84, 170), 6)  # cover peeking behind
    rrect(d, x0, y0, x1, y1, r=10, fill=(252, 248, 236), w=6)
    gap = (y1 - y0) / 10
    for j in range(1, 10): line(d, [(x0 + 20, y0 + j * gap), (x1 - 20, y0 + j * gap)], 3, (170, 200, 230))
    line(d, [(x0 + 90, y0 + 6), (x0 + 90, y1 - 6)], 3, (230, 150, 150))
    for j, (row, l) in enumerate(lines):
        if shown > j:
            k = min(1, shown - j)
            c.text(d, x0 + 110, y0 + row * gap - gap * 0.32, l[:max(1, int(len(l) * k))], size, s2.PURPLE, anchor='lm')
            if j == under and k >= 1:
                w = c.tw(l, size); line(d, [(x0 + 110, y0 + row * gap - gap * 0.02), (x0 + 110 + w, y0 + row * gap - gap * 0.02)], 6, s2.PURPLE)

def dial(d, x, y, r, ang):
    """Rotary dial close-up, turned ang degrees; finger holes with numbers, the metal finger stop."""
    circ(d, x, y, r * 1.18, fill=(40, 38, 42), w=10)
    circ(d, x, y, r, fill=(210, 204, 190), w=8)
    for j in range(10):
        a = math.radians(-60 + j * 28 + ang)
        hx, hy = x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a)
        circ(d, hx, hy, r * 0.17, fill=(40, 38, 42), w=6)
        ctext(d, hx, hy, str((j + 1) % 10), r * 0.16, WHITE)
    circ(d, x, y, r * 0.34, fill=(240, 236, 224), w=7)
    ctext(d, x, y, 'B', r * 0.26, INK)
    a = math.radians(80); line(d, [(x + r * 0.95 * math.cos(a), y + r * 0.95 * math.sin(a)), (x + r * 1.2 * math.cos(a), y + r * 1.2 * math.sin(a))], 14, (190, 190, 200))

def knocks_at(d, pts, t, t0, k=0.7):
    for j, (x, y) in enumerate(pts):
        tj = t0 + j * 0.28
        if t > tj:
            sh = 6 * math.sin((t - tj) * 60) * max(0, 1 - (t - tj) * 3)
            starburst(d, x + sh, y, min(1, pop(t, tj)) * k, 'KNOCK')

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP[0]
    if i == 0:
        # sound-off frame: Mia in dusty Studio B at night, the old handset at her ear, eyes wide; her own voice comes through the wall
        cradle(d, M, ONE)
        p = sitting(d, M, t + (0.5 if t < 0.2 else 0), c.tag_face('scared') if t < 1.8 else f, ONE, look=1, held=True)  # +0.5: no blink on frame one
        s1.bubble(d, 690, 560, ['"YOU\'RE ON', 'THE AIR"'], 64, (1050, 760), 1)
        sign(d, 820, 800, 'MY VOICE?!', min(1, pop(t, pp[0])), 52, RED, WHITE)
        if t > pp[1]: sign(d, 300, 1600, 'STUDIO B', min(1, pop(t, pp[1])), 54, (206, 196, 168), (70, 60, 52))
    elif i == 1:
        # the notebook up close, pages flipping until her handwriting fills the frame
        flip = min(1, t / 0.9)
        s2.notebook(d, 540, 1520, 900, lines_shown=99)
        if flip < 1:  # a page turning over from right to left
            w = 450 * math.cos(flip * math.pi); h = 900 * 0.68
            c.poly(d, [(540, 1520 - h), (540 + w, 1520 - h - 40 * math.sin(flip * math.pi)), (540 + w, 1520 - 40 * math.sin(flip * math.pi)), (540, 1520)], (244, 238, 222), 5)
        if t > pp[0]: starburst(d, 840, 640, min(1, pop(t, pp[0])), 'WHAT?!')
        if t > pp[1]: sign(d, 540, 1640, 'MY HANDWRITING', min(1, pop(t, pp[1])), 56, RED, WHITE)
    elif i == 2:
        # the last page: tonight's date, then the instructions write themselves in
        L = [(2, 'DEC 15 - TONIGHT'), (4, '3:15  CALL HER.'), (6, 'TELL HER NOT TO'), (7, 'OPEN THE DOOR.')]
        shown = 0
        if t > pp[0]: shown = min(1, (t - pp[0]) / 0.4)
        if t > pp[1]: shown = 1 + min(1, (t - pp[1]) / 0.4)
        if t > pp[2]: shown = 2 + min(2, (t - pp[2]) / 0.5)
        page(d, 110, 420, 970, 1600, L, shown, 64, under=3)
        sign(d, 820, 470, 'LAST PAGE', 1, 44, YEL, INK)
    elif i == 3:
        # 3:15 in Studio B: Mia sits at the dusty desk, then lifts the old handset
        held = t > pp[1]
        cradle(d, M, ONE, lifted=held)
        sitting(d, M, t, f, ONE, look=1 if not held else 0, held=held, la=-10, ra=40)
        if t > pp[0]: sign(d, 300, 1600, '3:15 AM', min(1, pop(t, pp[0])), 60, (20, 20, 26), (255, 160, 50))
    elif i == 4:
        # the dial turns by itself, nobody's finger in it
        ang = 0
        if t > pp[0]: ang = -150 * abs(math.sin((t - pp[0]) * 2.4))
        dial(d, 540, 1050, 300, ang)
        if t > pp[0]: starburst(d, 270, 610, min(1, pop(t, pp[0])), 'CLICK')
        if t > pp[1]: sign(d, 540, 1600, 'BY ITSELF', min(1, pop(t, pp[1])), 60, RED, WHITE)
    elif i == 5:
        # top: Mia in Studio B pressing the handset to her ear, turning to the wall; bottom: next door, Mia at the mic, on air
        cradle(d, M, TOP)
        sitting(d, M, t, f, TOP, look=1, held=True)
        if t > pp[0]: starburst(d, 880, 560, min(1, pop(t, pp[0])) * 0.9, 'THUMP')
        M2 = c.MAP[1]
        s1.studio(d, M2, t, 'smile', box=BOT, clock_at=(3, 15), lit=True, phone=True, look=0)
        if t > pp[1]: sign(d, 800, 850, 'MYSELF?!', min(1, pop(t, pp[1])), 54, RED, WHITE)
        if t > pp[2]: s1.bubble(d, 760, 1230, ['"YOU\'RE ON', 'THE AIR"'], 52, (620, 1420), min(1, pop(t, pp[2])))
    elif i == 6:
        # top: Mia reads the notebook into the phone; bottom: next door, the other Mia's coffee tips over, just like the page said
        cradle(d, M, TOP)
        sitting(d, M, t, f, TOP, look=0, held=True)
        bx, by = M(200, BDESK + 4)
        s1.clipped(d, TOP, lambda ld: s2.notebook(ld, bx, by, 300 * scale(M)))  # open on the desk in front of her
        if t > pp[0]: s1.bubble(d, 790, 470, ['"IN TEN SECONDS,', 'YOU\'LL SPILL..."'], 40, (600, 640), min(1, pop(t, pp[0])))
        M2 = c.MAP[1]
        tip = min(1, max(0, (t - pp[1]) / 0.45)) if t > pp[1] else 0
        spill = min(1, max(0, (t - pp[1] - 0.25) / 0.6)) if t > pp[1] else 0
        s1.studio(d, M2, t, 'o' if tip > 0 else 'smile', box=BOT, clock_at=(3, 15), lit=True, phone=True, tip=tip, spill=spill, look=1 if tip > 0 else 0)
        if t > pp[1] + 0.3: starburst(d, 190, 1430, min(1, pop(t, pp[1] + 0.3)) * 0.8, 'SPLASH')
    else:
        # top: Mia in Studio B freezes, handset in hand, knocks at the edge of the frame; bottom: the hallway, empty, knocks on Studio B's door
        cradle(d, M, TOP)
        sitting(d, M, t, f, TOP, look=1, held=True)
        knocks_at(d, [(930, 480), (900, 700), (940, 900)], t, pp[0], k=0.85)
        if t > pp[0]: sign(d, 230, 580, '3:40 AM', min(1, pop(t, pp[0])), 50, (20, 20, 26), (255, 80, 60))
        M2 = c.MAP[1]
        s2.door_labels(d, M2, a_on=True)
        if t > pp[1]:
            x0, y0 = M2(s2.DOOR_B[0], s2.DOOR_B[1]); x1, y1 = M2(s2.DOOR_B[2], s2.DOOR_B[3])
            knocks_at(d, [M2(720, 760), M2(870, 900), M2(760, 1060)], t, pp[1], k=0.85)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .5), (1, .8), (2, .95), (3, .9), (4, .8), (5, .9), (6, .9), (7, .7), (7, .99)])
