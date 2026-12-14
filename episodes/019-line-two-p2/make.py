"""The Caller on Line Two, Part 2 (comic style). Usage: make.py preview | render [--force]
Studio props come from Part 1's make.py. New backgrounds: radio_hall and studio_b (make_bg.py here, points listed there)."""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('s1', os.path.join(HERE, '..', '019-line-two-p1', 'make.py'))
s1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(s1)  # Part 1's studio props

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ['THE CALL CAME FROM', 'A LOCKED ROOM'], 'FOLLOW FOR PART 3', 1640
HOOK_Y = 1270  # over the line between the panels: the padlocked door above and the phone's screen below stay visible
SCENES = [
    [('nervous', 'So a caller'), ('nervous', 'on my overnight radio show')],
    [('nervous', "kept predicting exactly what I'd do,"), ('nervous', 'and then someone knocked on my studio door at 3:40.')],
    [('dramatic whisper', "I didn't open it.")],
    [('creeped out', 'Then I checked the caller ID.'), ('creeped out', 'Studio B.'), ('creeped out', 'The room right next door.')],
    [('nervous', 'Studio B has been locked since 1987.')],
    [('determined', 'At sunrise, I got the key.')],
    [('creeped out', 'Dust everywhere.'), ('creeped out', 'But the phone was off the hook.')],
    [('gasps', "And next to it, a notebook with everything she'd said."), ('dramatic whisper', 'In my own handwriting.')],
]
ONE, TOP, BOT = s1.ONE, s1.TOP, s1.BOT
CAPTION_Y = {}
# radio_hall points
DOOR_A, BOX_A = (110, 560, 420, 1300), (150, 470, 380, 535)
DOOR_B, PLATE_B = (640, 560, 950, 1300), (680, 470, 910, 535)
HALL_FLOOR = 1300
# studio_b points
BDESK = 1150
RPHONE = (760, 1150)   # bottom centre of the old rotary phone on Studio B's desk
NOTE = (560, 1150)     # bottom centre of the notebook, left of the phone

def panels(i, t, T):
    if i == 0: return [(TOP, 'radio_hall', (795, 690), None, 1.25), (BOT, 'radio_night', (850, 1110), None, 2.6)]
    if i == 1: return [(ONE, 'radio_night', (540, 960), None, 1.05)]
    if i == 2: return [(ONE, 'radio_night', (640, 850), None, 1.35)]
    if i == 3: return [(TOP, 'radio_night', (850, 1120), None, 2.6), (BOT, 'radio_hall', (540, 790), None, 1.0)]
    if i == 4: return [(ONE, 'radio_hall', (795, 780), None, 1.55)]
    if i == 5: return [(ONE, 'radio_hall', (640, 900), (255, 150, 60, 50), 1.2)]
    if i == 6: return [(ONE, 'studio_b', (540, 980), None, 1.05)]
    return [(TOP, 'studio_b', (600, 1080), None, 2.4), (BOT, 'studio_b', (420, 1100), None, 1.35)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][0][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][3][0], g[1]['words'][9][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][0][0], g[2]['words'][1][0]],
            lambda: [g[0]['words'][4][0], g[0]['words'][6][0]],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['words'][0][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][4][0], g[1]['words'][0][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 0: return [(0.05, 'beep'), (pp[0], 'beep')]
    if i == 1: return [(pp[1] + 0.28 * k, 'step') for k in range(3)]
    if i == 3: return [(pp[1], 'beep')]
    if i == 5: return [(pp[0], 'creak')]
    if i == 6: return [(0.05, 'creak'), (pp[0], 'whoosh')]
    if i == 7: return [(pp[0], 'whoosh')]
    return []

# ---------- props ----------
def scale(M): return s1.scale(M)

def door_labels(d, M, a_on=True, a=True):
    """ON AIR box above Studio A, STUDIO B plate above Studio B (both drawn on the background's blank boxes)."""
    sc = scale(M)
    x0, y0 = M(BOX_A[0], BOX_A[1]); x1, y1 = M(BOX_A[2], BOX_A[3])
    if a:
        rrect(d, x0, y0, x1, y1, r=6 * sc, fill=(255, 64, 60) if a_on else (120, 36, 40), w=5 * sc)
        ctext(d, (x0 + x1) / 2, (y0 + y1) / 2, 'ON AIR', 40 * sc, WHITE)
    x0, y0 = M(PLATE_B[0], PLATE_B[1]); x1, y1 = M(PLATE_B[2], PLATE_B[3])
    rrect(d, x0, y0, x1, y1, r=6 * sc, fill=(206, 196, 168), w=5 * sc)
    ctext(d, (x0 + x1) / 2, (y0 + y1) / 2, 'STUDIO B', 40 * sc, (70, 60, 52))

def padlock(d, M, k=1.0, open_=0.0, sign1987=True, glint=0.0):
    """Chain across Studio B's door with a big brass padlock, and a yellowed 'LOCKED 1987' notice taped above it."""
    sc = scale(M) * k
    hx, hy = M(DOOR_B[2] - 30, 920)  # by the handle
    lx, ly = M((DOOR_B[0] + DOOR_B[2]) / 2 + 20, 1010)
    if open_ < 0.5:  # the chain: links in a sag from the door frame to the handle
        ax, ay = M(DOOR_B[0] - 10, 900)
        for j in range(12):
            u = j / 11; x = ax + (hx - ax) * u; y = ay + (hy - ay) * u + 70 * sc * math.sin(u * math.pi)
            d.ellipse([P(x - 16 * sc), P(y - 9 * sc), P(x + 16 * sc), P(y + 9 * sc)], outline=(150, 150, 160), width=P(7 * sc))
    lx, ly = (hx + M(DOOR_B[0] - 10, 900)[0]) / 2, (hy + M(0, 900)[1]) / 2 + 80 * sc
    lift = 30 * sc * open_
    d.arc([P(lx - 30 * sc), P(ly - 80 * sc - lift), P(lx + 30 * sc), P(ly - 10 * sc - lift)], 180, 360, fill=INK, width=P(18 * sc))
    d.arc([P(lx - 30 * sc), P(ly - 80 * sc - lift), P(lx + 30 * sc), P(ly - 10 * sc - lift)], 180, 360, fill=(170, 170, 180), width=P(9 * sc))
    if open_ < 0.5:
        line(d, [(lx - 30 * sc, ly - 45 * sc), (lx - 30 * sc, ly - 20 * sc)], 9 * sc, (170, 170, 180))
    line(d, [(lx + 30 * sc, ly - 45 * sc - lift), (lx + 30 * sc, ly - 20 * sc)], 9 * sc, (170, 170, 180))
    rrect(d, lx - 50 * sc, ly - 30 * sc, lx + 50 * sc, ly + 60 * sc, r=14 * sc, fill=(212, 164, 60), w=7 * sc)
    circ(d, lx, ly + 12 * sc, 10 * sc, fill=INK, outline=None, w=0); line(d, [(lx, ly + 12 * sc), (lx, ly + 36 * sc)], 7 * sc, INK)
    if glint > 0: starburst(d, lx + 90 * sc, ly - 60 * sc, glint * 0.55, 'CLICK!')
    if sign1987:
        nx, ny = M((DOOR_B[0] + DOOR_B[2]) / 2, 820)
        c.poly(d, [(nx - 120 * sc, ny - 62 * sc), (nx + 122 * sc, ny - 56 * sc), (nx + 118 * sc, ny + 62 * sc), (nx - 116 * sc, ny + 58 * sc)], (238, 226, 180), 5 * sc)
        for tx in (-1, 1): d.rectangle([P(nx + tx * 110 * sc - 18 * sc), P(ny - 70 * sc), P(nx + tx * 110 * sc + 18 * sc), P(ny - 52 * sc)], fill=(200, 200, 190))
        ctext(d, nx, ny - 24 * sc, 'LOCKED', 40 * sc, (170, 40, 40))
        ctext(d, nx, ny + 24 * sc, '1987', 46 * sc, INK)

def big_screen(d, M, t, text='STUDIO B', blink=True):
    """The desk phone, drawn close: its caller-ID screen reads STUDIO B, line 2 blinking."""
    s1.desk_phone(d, M, t, ring=blink, lit=not blink, screen=None)
    sc = scale(M); x0, y0 = M(s1.PHONE[0], s1.PHONE[1]); x1, _ = M(s1.PHONE[2], s1.PHONE[3]); w = x1 - x0
    sx0, sy0, sx1, sy1 = x0 + w * 0.1, y0 + 32 * sc, x0 + w * 0.5, y0 + 62 * sc
    rrect(d, sx0, sy0, sx1, sy1, r=4 * sc, fill=(170, 210, 160), w=4 * sc)
    ctext(d, (sx0 + sx1) / 2, (sy0 + sy1) / 2, text, 15 * sc, INK)
    return (sx0, sy0, sx1, sy1)

def rotary(d, M, off_hook=True, t=0, k=1.0):
    """Studio B's old black rotary phone; off_hook: the handset hangs over the desk edge on its coiled cord."""
    sc = scale(M) * k; bx, by = M(*RPHONE)
    c.poly(d, [(bx - 95 * sc, by), (bx - 70 * sc, by - 90 * sc), (bx + 70 * sc, by - 90 * sc), (bx + 95 * sc, by)], (40, 38, 42), 6 * sc)
    circ(d, bx, by - 48 * sc, 40 * sc, fill=(210, 204, 190), w=5 * sc)
    for j in range(10):
        a = math.radians(-60 + j * 28); circ(d, bx + 28 * sc * math.cos(a), by - 48 * sc + 28 * sc * math.sin(a), 6 * sc, fill=(40, 38, 42), outline=None, w=0)
    circ(d, bx, by - 48 * sc, 9 * sc, fill=(40, 38, 42), outline=None, w=0)
    for sx in (-1, 1): rrect(d, bx + sx * 50 * sc - 12 * sc, by - 104 * sc, bx + sx * 50 * sc + 12 * sc, by - 88 * sc, r=4 * sc, fill=(40, 38, 42), w=4 * sc)
    if off_hook:  # handset dangling down the front of the desk
        sw = 10 * sc * math.sin(t * 2.2)
        hx, hy = bx + 120 * sc + sw, by + 230 * sc
        pts = [(bx + 80 * sc, by - 10 * sc)] + [(bx + 80 * sc + (hx - bx - 80 * sc) * u + 9 * sc * math.sin(u * 36), by - 10 * sc + (hy - by + 10 * sc - 60 * sc) * u) for u in [k / 16 for k in range(1, 17)]]
        line(d, pts, 5 * sc, INK)
        rrect(d, hx - 20 * sc, hy - 70 * sc, hx + 20 * sc, hy + 70 * sc, r=18 * sc, fill=(40, 38, 42), w=5 * sc)
        for yy in (-58, 58): circ(d, hx, hy + yy * sc, 26 * sc, fill=(40, 38, 42), w=5 * sc)
    else:
        rrect(d, bx - 80 * sc, by - 120 * sc, bx + 80 * sc, by - 92 * sc, r=14 * sc, fill=(40, 38, 42), w=5 * sc)

PURPLE = (120, 50, 170)
NOTE_LINES = ['3:15 LINE TWO', "YOU'LL SPILL", 'YOUR COFFEE', 'HEADPHONES', 'WILL CRACKLE', '3:40 KNOCK.', "DON'T OPEN IT."]
def notebook(d, x, y, w, k=1.0, lines_shown=99):
    """Open notebook, blue cover, lined pages, the predictions in purple handwriting. x, y: bottom centre; w: width."""
    if k <= 0.05: return
    w *= k; h = w * 0.68
    rrect(d, x - w / 2 - 10 * k, y - h - 10 * k, x + w / 2 + 10 * k, y + 8 * k, r=12 * k, fill=(46, 84, 170), w=6 * k)
    for sx in (-1, 1):
        x0, x1 = (x - w / 2, x - 4 * k) if sx < 0 else (x + 4 * k, x + w / 2)
        rrect(d, x0, y - h, x1, y, r=6 * k, fill=(252, 248, 236), w=4 * k)
        for j in range(8): line(d, [(x0 + 10 * k, y - h + (j + 1.4) * h / 9), (x1 - 10 * k, y - h + (j + 1.4) * h / 9)], 2 * k, (170, 200, 230))
    line(d, [(x, y - h), (x, y)], 5 * k, INK)
    size = w * 0.052
    for j, l in enumerate(NOTE_LINES[:lines_shown]):
        col = 0 if j < 4 else 1
        row = j if j < 4 else j - 4
        lx = x - w / 2 + 18 * k if col == 0 else x + 18 * k
        c.text(d, lx, y - h + (row * 2 + 1.35) * h / 9, l, size, PURPLE, anchor='lm')

def dust(d, box, t, n=60, seed=3):
    """Dust drifting in the air, inside box."""
    x0, y0, x1, y1 = box
    for j in range(n):
        u = ((j * 0.6180339) % 1); v = ((j * 0.4142 + t * (0.02 + 0.03 * (j % 3))) % 1)
        x = x0 + (x1 - x0) * ((u + 0.03 * math.sin(t * 1.3 + j)) % 1); y = y0 + (y1 - y0) * v
        r = 3 + (j % 3) * 2
        circ(d, x, y, r, fill=(236, 226, 200), outline=None, w=0)

def standing(d, M, t, f, x, y, s, **kw):
    """Mia standing (no headphones: she's off air) at background point x, y."""
    X, Y = M(x, y); return c.cast(d, 'mia', X, Y, s=s * scale(M), face=f, t=t, **kw)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP[0]
    if i == 0:
        # sound-off frame: top, the padlocked STUDIO B door marked 1987; bottom, the phone's caller ID reads STUDIO B, line 2 blinking
        door_labels(d, M, a=False); padlock(d, M)
        M2 = c.MAP[1]
        s1.clipped(d, BOT, lambda ld: s1.desk_top(ld, M2))
        s1.clipped(d, BOT, lambda ld: big_screen(ld, M2, t))
        if t > pp[0]: sign(d, 300, 1180, 'LINE 2', min(1, pop(t, pp[0])), 54, (20, 20, 26), (255, 160, 50))
        if t > pp[1]: sign(d, 540, 1600, 'NOBODY EVER CALLS', min(1, pop(t, pp[1])), 50, YEL, INK)
    elif i == 1:
        # recap in the main studio: the calm voice called every move; at 3:40, the knocks on the studio door
        knock = t > pp[1]
        s1.studio(d, M, t, f, clock_at=(3, 40) if knock else (3, 15), lit=True, phone=True, tip=1, spill=1, look=1 if knock else 0)
        px, py = M(s1.PHONE[0] + 100, s1.PHONE[1] - 10)
        if t > pp[0] and not knock: s1.bubble(d, 560, 1470, ['"NOW YOU\'LL...', 'NOW YOU\'LL..."'], 48, (px, py + 30), min(1, pop(t, pp[0])))
        if knock:
            x0, y0 = M(s1.DOOR[0], s1.DOOR[1]); x1, y1 = M(s1.DOOR[2], s1.DOOR[3])
            s1.knocks(d, max(120, x0), y0 + 300, min(960, x1), y0 + 500, t, pp[1], k=0.7)
            sign(d, 300, 1500, '3:40 AM', min(1, pop(t, pp[2])) if t > pp[2] else 0, 60, (20, 20, 26), (255, 80, 60))
    elif i == 2:
        # she slides down behind the desk, only her eyes and headphones above it, staring at the door; the door stays shut
        sink = min(1, t / 0.6)
        s1.clipped(d, ONE, lambda ld: (s1.clock(ld, M, 3, 40), s1.onair(ld, M)))
        s1.clipped(d, ONE, lambda ld: s1.mic(ld, M))
        sc = scale(M); x, y = M(s1.MIA[0], s1.MIA[1] + 170 * sink); s = s1.MIA[2] * sc
        top = M(0, s1.DESK)[1]
        def body(ld):
            p = c.cast(ld, 'mia', x, y, s=s, look=1, face=f, t=t, la=170, ra=-170)
            s1.headphones(ld, p, s); return p
        s1.clipped(d, (0, 0, 1080, top), body)
        s1.clipped(d, ONE, lambda ld: s1.desk_top(ld, M))
        s1.clipped(d, ONE, lambda ld: s1.desk_phone(ld, M, t, lit=True))
        if t > pp[0]:
            x0, y0 = M(s1.DOOR[0], s1.DOOR[1]); x1, y1 = M(s1.DOOR[2], s1.DOOR[3])
            sign(d, min(860, (x0 + x1) / 2), max(420, y0 + 180), 'NOPE.', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 3:
        # top: the caller-ID close-up; bottom: the hallway, the STUDIO B door right next to her studio's ON AIR door
        rect = s1.clipped(d, TOP, lambda ld: big_screen(ld, M, t, blink=False))
        if t > pp[0]: starburst(d, 300, 800, min(1, pop(t, pp[0])) * 0.7, 'CALLER ID')
        M2 = c.MAP[1]; door_labels(d, M2)
        if t > pp[1]: sign(d, 540, 1260, 'STUDIO B?!', min(1, pop(t, pp[1])), 60, RED, WHITE)
        if t > pp[2]:  # an arrow from her door to the next one
            ax, ay = M2((DOOR_A[0] + DOOR_A[2]) / 2, 1010); bx, by = M2((DOOR_B[0] + DOOR_B[2]) / 2, 1010)
            k = min(1, pop(t, pp[2])); ex = ax + (bx - ax) * k
            line(d, [(ax, ay), (ex, ay)], 18, INK); line(d, [(ax, ay), (ex, ay)], 10, YEL)
            c.poly(d, [(ex + 40, ay), (ex - 10, ay - 34), (ex - 10, ay + 34)], YEL, 6)
            sign(d, 540, 1480, 'RIGHT NEXT DOOR', k, 48, YEL, INK)
    elif i == 4:
        # the old door up close: chain, padlock, the notice
        door_labels(d, M, a_on=False, a=False); padlock(d, M, k=1.0)
        if t > pp[0]: starburst(d, 260, 1450, min(1, pop(t, pp[0])) * 0.7, 'LOCKED')
        if t > pp[1]: sign(d, 600, 1640, 'SINCE 1987', min(1, pop(t, pp[1])), 60, (20, 20, 26), YEL)
    elif i == 5:
        # sunrise in the hallway (warm light on the floor), Mia at the old door with the key; the padlock clicks open
        sc = scale(M)
        x0, y0 = M(0, HALL_FLOOR); x1, y1 = M(1080, 1920)
        door_labels(d, M, a_on=False)
        opened = t > pp[0]
        padlock(d, M, open_=1.0 if opened else 0.0, glint=min(1, pop(t, pp[0])) if opened else 0)
        p = standing(d, M, t, f, 470, 1560, 1.55, look=1, ra=100 + 6 * math.sin(t * 3), la=-15)
        kx, ky = p['rh']  # the key in her hand
        circ(d, kx + 26, ky - 4, 18, fill=(230, 190, 70), w=6); line(d, [(kx + 44, ky - 4), (kx + 96, ky - 4)], 12, INK); line(d, [(kx + 44, ky - 4), (kx + 96, ky - 4)], 6, (230, 190, 70))
        sign(d, 280, 1640, '6:12 AM', 1, 54, (20, 20, 26), (255, 170, 80))
    elif i == 6:
        # inside Studio B: dust in the morning light; the old phone off the hook
        rotary(d, M, off_hook=True, t=t, k=1.6)
        p = standing(d, M, t, f, 300, 1800, 1.75, look=1, la=150 if t < pp[0] + 1.2 else -20, ra=20)
        dust(d, ONE, t, n=70)
        if t > pp[0]: starburst(d, 280, 520, min(1, pop(t, pp[0])) * 0.7, 'COUGH!')
        if t > pp[1]:
            bx, by = M(*RPHONE)
            sign(d, min(840, bx), max(300, by - 260 * scale(M)), 'OFF THE HOOK', min(1, pop(t, pp[1])), 50, YEL, INK)
    else:
        # top: the notebook next to the phone, every prediction in purple; bottom: Mia holding it, recognising her own writing
        # drawn at screen scale: notebook left, the old phone right, both below the caption
        MF = lambda x, y: (x - RPHONE[0] + 880, y - RPHONE[1] + 950)
        s1.clipped(d, TOP, lambda ld: (rotary(ld, MF, off_hook=True, t=t, k=1.3), notebook(ld, 420, 950, 620, lines_shown=99)))
        if t > pp[0]: starburst(d, 880, 520, min(1, pop(t, pp[0])) * 0.6, 'GASP')
        M2 = c.MAP[1]
        p = standing(d, M2, t, f, 420, 1500, 1.4, look=0, la=150, ra=-150)
        hx, hy = p['head']
        notebook(d, hx, hy + 400, 300, k=1.0, lines_shown=99)
        if t > pp[1]: sign(d, 540, 1150, 'MY HANDWRITING', min(1, pop(t, pp[1])), 54, RED, WHITE)
        dust(d, BOT, t, n=25)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .3), (1, .4), (1, .95), (2, .8), (3, .5), (3, .95), (4, .8), (5, .8), (6, .8), (7, .6), (7, .97)])
