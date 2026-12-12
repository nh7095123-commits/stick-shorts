"""Room 9, Part 3 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, sign, starburst, face, line, circ, ctext, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('p1', os.path.join(HERE, '..', '017-room-nine-p1', 'make.py'))
p1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(p1)  # the story's props

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6  # tail: the comment prompt
CAPTION_Y = {5: 1100}
PART, HOOK, END_CARD, END_Y = 3, ['MY NAME WAS', 'ON THE LIST'], 'BRING THE TOWELS?', 1010
SCENES = [
    [('dramatic whisper', "So my hotel's walled-up Room 9 calls for towels at 3 AM, and the owner knew.")],
    [('curious', 'He showed me the back of the switchboard.'), ('curious', 'One red wire runs straight through the wall.')],
    [('gasps', 'Into the retirement home next door.'), ('gasps', 'Room 9 is still there.'), ('gasps', "It's just on their side now.")],
    [('warm', 'Mrs. June has lived in it since 1962, and every night clerk has brought her towels.'), ('laughing', "It's a tradition.")],
    [('curious', "He showed me a list of every clerk's name."), ('curious', 'Sixty years of them.')],
    [('creeped out', 'The last name on the list was mine.'), ('dramatic whisper', 'In the same old ink as the first.')],
]
ONE, TOP, BOT = p1.ONE, p1.TOP, p1.BOT
LIFT, MORNING = p1.LIFT, p1.MORNING
BOARD = ('r9_desk_night', (350, 420), LIFT, 2.2)
HOLE = (560, 600)  # where the red wire goes into the lobby wall (r9_desk_night)
INKC = (112, 70, 42)  # the list's old brown ink
NAMES = [('Ruth', '1962'), ('Harold', '1964'), ('Doris', '1967'), ('Lou', '1971'), ('Carmen', '1975'), ('Frank', '1979'), ('Denise', '1984'),
         ('Tom', '1988'), ('Gloria', '1993'), ('Sam', '1999'), ('Nora', '2004'), ('Eli', '2010'), ('Jada', '2017'), ('Mia', '')]

def panels(i, t, T):
    if i in (0, 1): return [(ONE,) + BOARD]
    if i == 2: return [(ONE,) + p1.HALL_CLOSE]
    if i == 3: return [(ONE, 'r9_hall_night', (540, 810), LIFT, 3.0)]
    if i == 4: return [(ONE, 'r9_desk_night', (420, 600), MORNING, 2.2)]
    return [(TOP, 'r9_desk_night', (420, 600), MORNING, 2.2), (BOT, 'r9_desk_night', (560, 400), MORNING, 3.0)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][10][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][0][0], g[2]['words'][3][0]],
            lambda: [g[0]['words'][7][0], g[0]['words'][10][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][0][0]],
            lambda: [g[0]['words'][7][0], g[1]['words'][7][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {1: lambda: [(pp[1], 'whoosh')], 2: lambda: [(pp[0], 'creak')], 5: lambda: [(pp[0], 'whoosh')]}.get(i, list)()

def red_wire(d, M, k=1.0):
    """The one red wire: out of the open switchboard's side, along the wall, into a hole. k: how far along it is drawn."""
    x0, y0 = M(p1.SWITCH[0], p1.SWITCH[1]); x1, y1 = M(p1.SWITCH[2], p1.SWITCH[3])
    hx, hy = M(*HOLE)
    sy = y0 + (y1 - y0) * 0.8  # low on the board, clear of the hook card
    pts = [(x0 + (x1 - x0) * 0.5, sy), (x1, sy), (x1 + (hx - x1) * 0.5, sy + 20), (hx, hy)]
    circ(d, hx, hy, 26, fill=(20, 16, 14), w=6)
    n = max(2, int(2 + k * 2))
    seg = pts[:n]
    if k < 1 and n < len(pts):  # the growing tip
        a, b = pts[n - 1], pts[n]; u = (k * 2) % 1
        seg = seg + [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)]
    line(d, seg, 20, INK); line(d, seg, 12, (226, 40, 40))

def flashlight_beam(d, x, y, tx, ty, w=150, alpha=80):
    """A soft flashlight beam from (x, y) to (tx, ty), translucent, drawn before the characters."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ang = math.atan2(ty - y, tx - x); px, py = -math.sin(ang), math.cos(ang)
    ld.polygon([(P(x), P(y)), (P(tx + px * w), P(ty + py * w)), (P(tx - px * w), P(ty - py * w))], fill=(255, 240, 170, alpha))
    d._image.alpha_composite(lay)

def mia_light(d, t, f, box=ONE, x=850, head_y=1480, s=1.4):
    """Mia close, holding a flashlight up toward the switchboard."""
    p = p1.clipped(d, box, lambda ld: c.cast(ld, 'mia', x, head_y + 335 * s, s=s, look=-1, face=f, t=t, la=-125, ra=12))  # flashlight held up and out to her left, clear of her face
    hx, hy = p['lh']
    c.rrect(d, hx - 18, hy - 40, hx + 18, hy + 30, r=8, fill=(60, 60, 68), w=5)
    return p

def june_hatch(d, box, t, wave=True, face='smile'):
    """Mrs. June seen through the towel hatch, waving, cut to the hatch."""
    x0, y0, x1, y1 = box; w = x1 - x0; s = w / 330
    ra = 128 + 22 * math.sin(t * 8) if wave else 18
    p1.clipped(d, box, lambda ld: p1.june(ld, x0 + w * 0.42, y0 + w * 0.55 + 335 * s, s=s, t=t, face=face, ra=ra, la=-20))

def the_list(d, x0, y0, x1, y1, rows, k=1.0, ring=None, first=False, size=48):
    """The clerks' list: yellowed paper, names and years in old brown ink. rows: which NAMES to show (index list or None for a gap)."""
    c.poly(d, [(x0, y0), (x1, y0 + 8), (x1 - 6, y1), (x0 + 4, y1 - 6)], (238, 222, 176), 7)
    ctext(d, (x0 + x1) / 2, y0 + 50, 'NIGHT DESK, ROOM 9 TOWELS', size * 0.62, INKC)
    line(d, [(x0 + 30, y0 + 86), (x1 - 30, y0 + 88)], 3, INKC)
    rh = (y1 - y0 - 120) / len(rows)
    for j, r in enumerate(rows):
        if j / len(rows) > k: break
        yy = y0 + 110 + rh * (j + 0.5)
        if r is None:
            ctext(d, (x0 + x1) / 2, yy, '. . .', size, INKC); continue
        n, yr = NAMES[r]
        ctext(d, x0 + 50, yy, n, size, INKC, anchor='lm')
        if yr: ctext(d, x1 - 50, yy, yr, size, INKC, anchor='rm')
        if ring is not None and r == len(NAMES) - 1 and ring > 0:
            d.arc([P(x0 + 20), P(yy - size * 0.9), P(x0 + 60 + size * 2.6), P(yy + size * 0.9)], 0, 360 * ring, fill=RED, width=P(9))
        if first and r == 0:
            d.rectangle([P(x0 + 30), P(yy - size * 0.7), P(x1 - 30), P(yy + size * 0.7)], outline=YEL, width=P(8))

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i in (0, 1):
        # the switchboard, opened: one red wire leaves it and runs into the lobby wall; Mia shines her flashlight on it
        M = c.MAP[0]
        p1.switchboard(d, M, back=True)
        grow = 1.0 if i == 0 else (min(1, (t - pp[1]) / 1.2) if t > pp[1] else 0.0)
        red_wire(d, M, grow)
        hx, hy = M(*HOLE)
        flashlight_beam(d, 618, 1378, hx - 40, hy)  # from the flashlight in her raised hand
        if i == 1: p1.clipped(d, ONE, lambda ld: p1.bell(ld, 230, 1500 + 350 * 1.3, s=1.3, look=1, t=t, face='flat', ra=120, la=-10))
        mia_light(d, t, f)
        if i == 0 and t > pp[0]: sign(d, 300, 1140, '3 AM', min(1, pop(t, pp[0])), 54, (20, 20, 26), (255, 80, 60))
        if i == 1 and t > pp[1] + 1.0: sign(d, 300, 1250, 'INTO THE WALL', min(1, pop(t, pp[1] + 1.0)), 46, RED, WHITE)
    elif i == 2:
        # back at the end wall: a hatch swings open in the wallpaper, warm light; Room 9 is on the other side
        M = c.MAP[0]
        k = min(1, (t - pp[0]) / 0.6) if t > pp[0] else 0
        box = p1.wallpaper(d, M, hatch=k)
        if t > pp[1]: june_hatch(d, box, t, wave=t > pp[2])
        c.cast(d, 'mia', 860, 1840, s=1.45, look=-1, face=f, t=t, la=-14, ra=14)
        if t > pp[0]: sign(d, 540, 420, 'RETIREMENT HOME', min(1, pop(t, pp[0])), 50, YEL, INK)
        if t > pp[1]: sign(d, 330, 1420, 'ROOM 9', min(1, pop(t, pp[1])), 56, RED, WHITE)
    elif i == 3:
        # close on the hatch: Mrs. June, waving; Mia hands the towels through
        M = c.MAP[0]
        box = p1.wallpaper(d, M, hatch=1)
        june_hatch(d, box, t, face='big' if t > g[1]['t0'] else 'smile')
        p1.towels(d, (box[0] + box[2]) / 2, box[3] + 115, 1.3)  # the towels, held up to the hatch
        p1.clipped(d, ONE, lambda ld: c.cast(ld, 'mia', 900, 1500 + 335 * 1.9, s=1.9, look=-1, face=f, t=t, la=-10, ra=10))
        if t > pp[0]: sign(d, 300, 330 + 60, 'SINCE 1962', min(1, pop(t, pp[0])), 54, YEL, INK)
        if t > pp[2]: starburst(d, 780, 520, min(1, pop(t, pp[2])) * 0.7, 'TRADITION')
    elif i == 4:
        # the list of every night clerk, filling in, sixty years of names
        k = min(1, (t - pp[0]) / 2.6) if t > pp[0] else 0
        the_list(d, 110, 360, 970, 1700, list(range(len(NAMES) - 1)) + [None], k=k, size=46)
        if t > pp[1]: sign(d, 700, 1640, '60 YEARS', min(1, pop(t, pp[1])), 56, RED, WHITE)
    else:
        # the bottom of the list: Mia's name, ringed; the same brown ink as Ruth, 1962, on line one. Below: Mia, scared
        ring = min(1, (t - pp[0]) / 0.5) if t > pp[0] else 0
        the_list(d, 90, 230, 990, 900, [0, None, 12, 13], ring=ring, first=t > pp[1], size=58)
        if t > pp[1]: sign(d, 760, 790, 'SAME INK', min(1, pop(t, pp[1])), 46, YEL, INK)
        p1.clipped(d, BOT, lambda ld: c.cast(ld, 'mia', 540, 1470 + 335 * 2.0, s=2.0, look=0, face=f, t=t, la=-8, ra=8))

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .95), (2, .5), (2, .95), (3, .8), (4, .5), (4, .95), (5, .6), (5, .99)])
