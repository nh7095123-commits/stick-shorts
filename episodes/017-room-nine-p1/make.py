"""Room 9, Part 1 (comic style). Usage: make.py preview | render [--force]
Also holds the story's props (switchboard, towels, handset, Mr. Bell, Mrs. June, note, coin); Parts 2 and 3 import them."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1500, 3: 1500, 4: 1500}
PART, HOOK, END_CARD, END_Y = 1, ['ROOM 9 CALLED', 'WE HAVE 8 ROOMS'], 'FOLLOW FOR PART 2', 1010
SCENES = [
    [('curious', 'I work the night desk at a tiny hotel.'), ('curious', 'Eight rooms.')],
    [('creeped out', 'So last night at 3 AM, when the old switchboard lit up for Room 9, I just stared at it.')],
    [('dramatic whisper', 'There is no Room 9.')],
    [('nervous', 'I picked up anyway.'), ('warm', 'A sweet old lady said, "Extra towels, please, dear. The usual."')],
    [('scared', 'Then the line went dead.')],
    [('curious', 'So I carried the towels to the end of the hall.')],
    [('gasps', "Past Room 8, there's just wallpaper.")],
    [('dramatic whisper', 'And from behind the wallpaper, someone knocked.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
# background coordinates (1080x1920 space)
SWITCH = (235, 265, 455, 590)   # the switchboard, on the plain board behind the desk (r9_desk_night)
COUNTER = 830                   # top of the counter (r9_desk_night)
WALL = (390, 412, 690, 900)     # the flowered end wall of the hall (r9_hall_night)
LIFT = (255, 222, 176, 46)  # the night backgrounds are very dark after posterising: lift them a little
DESK_WIDE = ('r9_desk_night', (420, 600), LIFT, 2.2)
DESK_CLOSE = ('r9_desk_night', (345, 430), LIFT, 3.2)
HALL_CLOSE = ('r9_hall_night', (540, 700), LIFT, 1.8)
MORNING = (255, 214, 160, 60)

def panels(i, t, T):
    if i in (0, 3, 4): return [(ONE,) + DESK_WIDE]
    if i in (1, 2): return [(ONE,) + DESK_CLOSE]
    if i == 5: return [(ONE, 'r9_hall_night', (540, 960), LIFT)]
    return [(ONE,) + HALL_CLOSE]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['words'][0][0]],
            lambda: [g[0]['words'][4][0], g[0]['words'][10][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][6][0], g[1]['words'][10][0]],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['words'][7][0]],
            lambda: [g[0]['words'][5][0]],
            lambda: [g[0]['words'][6][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    if i == 1: return [(pp[1], 'beep')]
    if i == 4: return [(pp[0], 'whoosh')]
    if i == 5: return [(0.3 + 0.5 * k, 'step') for k in range(4)]
    if i == 7: return [(pp[0] + 0.28 * k, 'step') for k in range(3)]
    return []

# ---------- helpers and props (Parts 2 and 3 import these) ----------
def clipped(d, box, fn):
    """Draw fn(layer_draw) on its own layer, cut to box, then lay it on the frame."""
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); r = fn(ImageDraw.Draw(lay))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return r

def lamp_xy(M, n):
    """Screen centre and radius of switchboard lamp n (1-8 in two rows of four, 9 on its own to the right)."""
    x0, y0 = M(SWITCH[0], SWITCH[1]); x1, y1 = M(SWITCH[2], SWITCH[3]); w, h = x1 - x0, y1 - y0
    if n == 9: return x0 + w * 0.84, y0 + h * 0.42, w * 0.075
    u = 0.13 + ((n - 1) % 4) * 0.165; v = 0.3 if n <= 4 else 0.56
    return x0 + w * u, y0 + h * v, w * 0.055

def switchboard(d, M, lit9=False, t=0, back=False):
    """The old wooden hotel switchboard. lit9: the Room 9 lamp glows orange. back: the panel swung open, wires inside."""
    x0, y0 = M(SWITCH[0], SWITCH[1]); x1, y1 = M(SWITCH[2], SWITCH[3]); w, h = x1 - x0, y1 - y0
    k = w / 220
    rrect(d, x0, y0, x1, y1, r=14 * k, fill=(118, 74, 42), w=8 * k)
    rrect(d, x0 + w * 0.05, y0 + h * 0.06, x1 - w * 0.05, y1 - h * 0.05, r=8 * k, fill=(46, 32, 26) if back else (92, 56, 32), w=4 * k)
    if back:  # front panel swung open to the left; inside, a grey bundle of wires (the red one is drawn by Part 3)
        c.poly(d, [(x0, y0), (x0 - w * 0.45, y0 - h * 0.06), (x0 - w * 0.45, y1 + h * 0.06), (x0, y1)], (128, 82, 48), 6 * k)
        d.rectangle([P(x0 + w * 0.06), P(y0 + h * 0.07), P(x1 - w * 0.06), P(y1 - h * 0.06)], fill=(96, 78, 62))
        for j in range(8):
            yy = y0 + h * (0.14 + j * 0.085)
            line(d, [(x0 + w * 0.1, yy), (x0 + w * 0.4, yy + h * 0.04), (x0 + w * 0.7, yy - h * 0.01), (x0 + w * 0.9, yy + h * 0.02)], 9 * k, INK)
            line(d, [(x0 + w * 0.1, yy), (x0 + w * 0.4, yy + h * 0.04), (x0 + w * 0.7, yy - h * 0.01), (x0 + w * 0.9, yy + h * 0.02)], 5 * k, (186, 186, 196))
        return (x0, y0, x1, y1)
    rrect(d, x0 + w * 0.25, y0 + h * 0.1, x0 + w * 0.75, y0 + h * 0.18, r=4 * k, fill=(214, 170, 70), w=3 * k)  # brass name plate
    ctext(d, x0 + w * 0.5, y0 + h * 0.14, 'ROOMS', 13 * k, INK)
    for n in range(1, 10):
        cx, cy, r = lamp_xy(M, n)
        on = n == 9 and lit9
        if on:
            for j in range(5):  # glow: opaque rings from warm orange to pale (alpha rings would punch holes)
                u = j / 4; col = tuple(int(a + (b - a) * u) for a, b in zip((150, 86, 40), (255, 210, 120)))
                circ(d, cx, cy, r * (2.4 - j * 0.3), fill=col, outline=None, w=0)
        circ(d, cx, cy, r, fill=(255, 160, 50) if on else (70, 52, 32), w=3 * k)
        if on: circ(d, cx - r * 0.3, cy - r * 0.3, r * 0.3, fill=(255, 236, 180), outline=None, w=0)
        ctext(d, cx, cy + r + 10 * k, str(n), 14 * k, (255, 226, 150))
        circ(d, cx, y0 + h * 0.82 if n < 9 else cy + h * 0.25, 5 * k, fill=INK, outline=None, w=0)  # jack
    if n == 9: line(d, [(x0 + w * 0.7, y0 + h * 0.06), (x0 + w * 0.7, y1 - h * 0.05)], 3 * k, (60, 40, 26))  # 9 sits apart
    for j, xx in enumerate((0.3, 0.55)):  # two cords hanging from the jacks
        line(d, [(x0 + w * xx, y0 + h * 0.82), (x0 + w * (xx + 0.04), y1 + h * 0.1), (x0 + w * (xx + 0.1), y1 + h * 0.02)], 4 * k, (40, 30, 26))
    return (x0, y0, x1, y1)

def towels(d, x, y, s=1.0):
    """A small stack of white folded towels, centred at x, bottom at y."""
    for j in range(3):
        yy = y - j * 30 * s
        rrect(d, x - 62 * s, yy - 30 * s, x + 62 * s, yy, r=12 * s, fill=(246, 246, 240), w=5 * s)
        line(d, [(x - 40 * s, yy - 15 * s), (x + 40 * s, yy - 15 * s)], 2.5 * s, (200, 200, 196))

def mia_towels(d, x, y, s, t, f, look=-1, bob=0.0):
    """Mia holding the towel stack in front of her."""
    p = c.cast(d, 'mia', x, y - bob, s=s, look=look, face=f, t=t, la=42, ra=-42)
    towels(d, (p['lh'][0] + p['rh'][0]) / 2, (p['lh'][1] + p['rh'][1]) / 2 + 45 * s, s * 1.1)
    return p

def mia_desk(d, x, head_y, s, t, f, look=-1, phone=None, lean=0):
    """Mia behind the counter (cut off at the counter top). phone: None | (jack_x, jack_y) - handset at her ear, cord to the switchboard."""
    top = c.MAP[0](0, COUNTER)[1]
    ra = 150 if phone else 18
    p = clipped(d, (0, 0, 1080, top), lambda ld: c.cast(ld, 'mia', x, head_y + 335 * s, s=s, look=look, face=f, t=t, la=-10, ra=ra, lean=lean))
    if phone:
        hx, hy = p['rh']
        line(d, [(hx, hy + 62 * s), (hx + 10 * s, top - 8), (phone[0] + 40, top - 8), phone], 4 * s, INK)  # down her side, never across her face
        rrect(d, hx - 14 * s, hy - 62 * s, hx + 14 * s, hy + 62 * s, r=14 * s, fill=(30, 30, 34), w=4 * s)
    return p

def bell(d, x, y, s=1.0, face='smile', look=0, t=0, pale=False, **kw):
    """Mr. Bell, the hotel owner: bald with grey sides, grey moustache, wine cardigan, red bow tie."""
    p = c.guy(d, x, y, s=s, hair='bald', hair_col=(200, 200, 205), mustache=True, top='sweater', shirt=(120, 52, 58), pants=(72, 62, 60),
              skin=(232, 232, 222) if pale else (232, 196, 166), face=face, look=look, t=t, **kw)
    hx, hy = p['head']; ny = hy + 84 * s * 0.8 + 14 * s
    c.poly(d, [(hx, ny), (hx - 22 * s, ny - 12 * s), (hx - 22 * s, ny + 12 * s)], (210, 40, 50), 3 * s)
    c.poly(d, [(hx, ny), (hx + 22 * s, ny - 12 * s), (hx + 22 * s, ny + 12 * s)], (210, 40, 50), 3 * s)
    circ(d, hx, ny, 6 * s, fill=(210, 40, 50), w=3 * s)
    return p

def june(d, x, y, s=1.0, face='smile', look=0, t=0, **kw):
    """Mrs. June: tiny, white curls, pink dressing gown."""
    return c.girl(d, x, y, s=s, hair='curly', hair_col=(246, 246, 250), clip=None, shirt=(240, 160, 190), bottom='pants', bottom_col=(240, 160, 190),
                  pearls=False, specs=True, skin=(240, 214, 196), face=face, look=look, t=t, **kw)

def coin(d, x, y, r, k=1):
    if k <= 0.05: return
    r *= k
    circ(d, x, y, r, fill=(206, 210, 218), w=max(3, r * 0.08))
    circ(d, x, y, r * 0.78, fill=None, outline=(150, 154, 164), w=max(2, r * 0.04))
    ctext(d, x, y, '1962', r * 0.5, (70, 74, 84))

def note(d, x, y, w, k=1, lines=None):
    """A small folded note in old handwriting."""
    if k <= 0.05: return
    w *= k; h = w * 0.62
    c.poly(d, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2 + w * 0.03), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2 - w * 0.02)], (248, 238, 210), max(3, w * 0.012))
    line(d, [(x - w / 2, y), (x + w / 2, y + w * 0.01)], max(2, w * 0.006), (210, 196, 160))
    for j, l in enumerate(lines or []):
        ctext(d, x, y - h * 0.22 + j * h * 0.36, l, w * 0.1, (80, 50, 110))

def wallpaper(d, M, hatch=0.0, pan=ONE):
    """The end wall's old flowered wallpaper, drawn over the blurry background so it reads; hatch (0..1): a small square
    flap in it swung open, warm light behind (Part 3)."""
    x0, y0 = M(WALL[0], WALL[1]); x1, y1 = M(WALL[2], WALL[3]); w = x1 - x0
    def body(ld):
        ld.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(104, 92, 80))
        st = w / 8
        for r in range(int((y1 - y0) / st) + 2):
            for q in range(10):
                fx = x0 + (q - 0.5 + 0.5 * (r % 2)) * st; fy = y0 + (r + 0.3) * st
                for a in range(5):
                    ang = math.radians(a * 72)
                    circ(ld, fx + st * 0.14 * math.cos(ang), fy + st * 0.14 * math.sin(ang), st * 0.09, fill=(150, 80, 92), outline=None, w=0)
                circ(ld, fx, fy, st * 0.07, fill=(226, 196, 120), outline=None, w=0)
                ld.ellipse([P(fx + st * 0.18), P(fy + st * 0.1), P(fx + st * 0.4), P(fy + st * 0.2)], fill=(84, 112, 84))
        line(ld, [(x0, y1 - w * 0.04), (x1, y1 - w * 0.04)], max(4, w * 0.03), (92, 64, 44))  # skirting board
    clipped(d, (max(x0, pan[0]), max(y0, pan[1]), min(x1, pan[2]), min(y1, pan[3])), body)  # never spill out of its panel
    if hatch > 0.02:  # the towel hatch, low in the wall
        hx0, hy0, hw = x0 + w * 0.32, y0 + (y1 - y0) * 0.55, w * 0.36
        d.rectangle([P(hx0), P(hy0), P(hx0 + hw), P(hy0 + hw)], fill=(255, 196, 110), outline=INK, width=P(max(4, w * 0.015)))
        c.poly(d, [(hx0, hy0), (hx0 - hw * 0.5 * hatch, hy0 - hw * 0.12 * hatch), (hx0 - hw * 0.5 * hatch, hy0 + hw * 1.12 * hatch), (hx0, hy0 + hw)], (150, 132, 108), max(3, w * 0.012))
        return (hx0, hy0, hx0 + hw, hy0 + hw)
    return (x0, y0, x1, y1)

def knock(d, M, t, t0, n=3):
    """KNOCK starbursts on the end wall, one after another, with a little shake."""
    x0, y0 = M(WALL[0], WALL[1]); x1, y1 = M(WALL[2], WALL[3])
    for j in range(n):
        tj = t0 + j * 0.28
        if t > tj:
            sh = 6 * math.sin((t - tj) * 60) * max(0, 1 - (t - tj) * 3)
            starburst(d, x0 + (x1 - x0) * (0.3 + 0.2 * j) + sh, y0 + (y1 - y0) * (0.35 + 0.15 * (j % 2)), min(1, pop(t, tj)) * 0.75, 'KNOCK')

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP[0]
    if i == 0:
        # sound-off hook: the switchboard, eight lamps dark, lamp 9 glowing; Mia behind the desk leaning away from it
        switchboard(d, M, lit9=True, t=t)
        mia_desk(d, 800, 1250, 1.6, t + 0.5, f, look=-1, lean=16)
        if t > pp[0]: sign(d, 330, 1180, '8 ROOMS', min(1, pop(t, pp[0])), 60, YEL, INK)
    elif i in (1, 2):
        # close on the switchboard: 3 AM, lamp 9 lights up; she stares
        lit = i == 2 or t > pp[1]
        switchboard(d, M, lit9=lit, t=t)
        clipped(d, ONE, lambda ld: c.cast(ld, 'mia', 830, 1600 + 335 * 1.35, s=1.35, look=-1, face=f, t=t, la=-10, ra=10))
        if i == 1:
            if t > pp[0]: sign(d, 300, 1580, '3:00 AM', min(1, pop(t, pp[0])), 60, (20, 20, 26), (255, 80, 60))
            if lit:
                cx, cy, r = lamp_xy(M, 9); starburst(d, cx - 60, cy - 170, min(1, pop(t, pp[1])) * 0.6, 'RING!')
        else:
            cx, cy, r = lamp_xy(M, 9)
            for n in range(1, 9):  # count the real rooms: 1 to 8 light up yellow ring by ring
                if t > 0.15 + n * 0.12:
                    x, y, rr = lamp_xy(M, n); circ(d, x, y, rr * 1.35, fill=None, outline=YEL, w=6)
            if t > pp[0]: sign(d, 380, 1300, 'THERE IS NO ROOM 9', min(1, pop(t, pp[0])), 54, RED, WHITE)
    elif i == 3:
        # she picks up: handset to her ear, cord to the switchboard; the old lady's voice
        switchboard(d, M, lit9=True, t=t)
        jx, jy, _ = lamp_xy(M, 9)
        mia_desk(d, 800, 1250, 1.6, t, f, look=-1, phone=(jx, jy + 120) if t > pp[0] else None)
        if t > pp[1]: sign(d, 360, 1060, 'EXTRA TOWELS?', min(1, pop(t, pp[1])), 48, WHITE, INK)
        if t > pp[2]: sign(d, 360, 1190, '"THE USUAL"', min(1, pop(t, pp[2])), 52, YEL, INK)
    elif i == 4:
        # the line goes dead: lamp 9 snaps off
        dead = t > pp[0]
        switchboard(d, M, lit9=not dead, t=t)
        jx, jy, _ = lamp_xy(M, 9)
        mia_desk(d, 800, 1250, 1.6, t, f, look=-1, phone=(jx, jy + 120))
        if dead: starburst(d, jx + 30, jy - 200, min(1, pop(t, pp[0])) * 0.6, 'CLICK')
    elif i == 5:
        # down the hall with the towels, to the flowered end wall
        wallpaper(d, M)
        mia_towels(d, 800, 1840, 1.5, t, f, look=-1, bob=8 * abs(math.sin(t * 6)))
        if t > pp[0]: sign(d, 540, 1000, 'END OF THE HALL', min(1, pop(t, pp[0])), 48, YEL, INK)
    else:
        # the end wall: no door, just flowered wallpaper; then someone knocks from behind it
        wallpaper(d, M)
        mia_towels(d, 840, 1840, 1.45, t, f, look=-1)
        if i == 6 and t > pp[0]: sign(d, 380, 1420, 'JUST WALLPAPER', min(1, pop(t, pp[0])), 52, YEL, INK)
        if i == 7: knock(d, M, t, pp[0])

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .9), (2, .9), (3, .9), (4, .9), (5, .6), (6, .9), (7, .95)])
