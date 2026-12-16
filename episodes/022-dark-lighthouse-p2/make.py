"""The Dark Lighthouse, Part 2 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 2, ['MY DEAD DAD WANTS', 'THAT SHIP TO SINK'], 'FOLLOW FOR PART 3', 1010
HOOK_Y = 640
SCENES = [
    [('creeped out', 'So at 3 AM, my dead father'), ('creeped out', 'locked himself in my lighthouse'), ('creeped out', 'and switched off the light.')],
    [('determined', 'I climbed the outside ladder to the gallery'), ('determined', 'and broke the glass.')],
    [('shocked', 'He was standing at the lamp.'), ('shocked', 'Older. Grey beard.'), ('shocked', 'Alive.')],
    [('dramatic whisper', '"They never found my body, son.'), ('dramatic whisper', 'Because I swam."')],
    [('scared', "The ship's horn blew again. Closer."), ('nervous', '"Dad, turn it on.'), ('nervous', 'There are people on that ship."')],
    [('serious', '"One man on that ship'), ('serious', 'threw me overboard twenty years ago."'), ('creeped out', '"Let it come."')],
    [('dramatic whisper', 'Then he put the lamp key in my hand.'), ('dramatic whisper', '"Your choice, Hale."')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
CAP = (40, 52, 90)  # Hale's navy keeper's knit cap
FR = (30, 34, 44)   # the lantern's iron frame
# Dad now: bald with grey sides, full grey beard, cream fisherman's sweater (Part 1's photo had dark hair)
GREY = (196, 196, 200)
DAD = dict(skin=(226, 180, 140), hair='bald', hair_col=GREY, shirt=(236, 226, 200), top='sweater', pants=(50, 54, 70), mustache=True)
DAD_YOUNG = {**DAD, 'hair_col': (90, 64, 44)}

def panels(i, t, T):
    return [[(ONE, 'lamp_room_night', (600, 1000))],
            [(ONE, 'lighthouse_gallery', (520, 960))],
            [(ONE, 'lamp_room_night', (560, 1000))],
            [(TOP, 'lighthouse_night', (420, 1150), (10, 14, 40, 70)), (BOT, 'lamp_room_night', (620, 900))],
            [(ONE, 'lamp_room_night', (480, 1000))],
            [(TOP, 'lighthouse_night', (360, 1100), (10, 14, 40, 90)), (BOT, 'lamp_room_night', (700, 860))],
            [(ONE, 'lamp_room_night', (520, 1000))]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][5][0], g[2]['words'][1][0]],
            lambda: [g[1]['words'][1][0]],
            lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['t0'], g[1]['t0']],
            lambda: [g[0]['words'][2][0], g[0]['words'][5][0], g[1]['t0']],
            lambda: [g[0]['t0'], g[1]['words'][1][0], g[2]['t0']],
            lambda: [g[0]['words'][5][0], g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(pp[1], 'whirr')], 1: lambda: [(0.1, 'step'), (0.5, 'step'), (0.9, 'step'), (pp[0], 'whoosh')],
            3: lambda: [(pp[1], 'splash')], 4: lambda: [(pp[0], 'whirr')], 5: lambda: [(pp[1], 'splash')]}.get(i, list)()

# ---------- props ----------
def beanie(d, p, s=1.0):
    """Navy knit keeper's cap on a guy() (p = what guy() returned)."""
    hx, top = p['head'][0], p['top']
    d.chord([P(hx - 84 * s), P(top - 40 * s), P(hx + 84 * s), P(top + 90 * s)], 180, 360, fill=CAP, outline=INK, width=P(6 * s))
    rrect(d, hx - 88 * s, top + 14 * s, hx + 88 * s, top + 44 * s, r=10, fill=(30, 40, 72), w=5 * s)
    for k in range(-3, 4): line(d, [(hx + k * 22 * s, top + 18 * s), (hx + k * 22 * s, top + 40 * s)], 3 * s, (60, 74, 120))

def beard(d, p, s=1.0, col=GREY):
    hx, hy = p['head']
    d.arc([P(hx - 70 * s), P(hy - 50 * s), P(hx + 70 * s), P(hy + 78 * s)], 10, 170, fill=col, width=P(26 * s))

def sleeves(d, x, y, s, p, shirt, skin):
    """Redraw the arms as sleeves: plain ink arms vanish on these dark night backgrounds and the hands look like they float."""
    neck = (x, y - 280 * s)
    for sx, h in ((-40, p['lh']), (40, p['rh'])):
        p0 = (neck[0] + sx * s, neck[1] + 20 * s)
        line(d, [p0, h], 20 * s); line(d, [p0, h], 11 * s, shirt)
        circ(d, h[0], h[1], 13 * s, fill=skin, w=7 * s)

def dad(d, x, y, s, t, fc='flat', la=-20, ra=20, look=0, young=False):
    p = c.guy(d, x, y, s=s, la=la, ra=ra, face=fc, look=look, t=t, **(DAD_YOUNG if young else DAD))
    sleeves(d, x, y, s, p, DAD['shirt'], DAD['skin'])
    beard(d, p, s, (90, 64, 44) if young else GREY)
    return p

def hale(d, x, y, s, t, f, **kw):
    p = c.cast(d, 'hale', x, y, s=s, face=f, t=t, **kw)
    sleeves(d, x, y, s, p, c.MSHIRT, c.SKIN); beanie(d, p, s); return p

def ship(d, x, y, t, s=1.0):
    """A dark freighter in the fog, bow to the right, with its red side light and white mast light."""
    c.poly(d, [(x - 260 * s, y - 70 * s), (x + 230 * s, y - 70 * s), (x + 300 * s, y - 120 * s), (x + 250 * s, y + 10 * s), (x - 230 * s, y + 10 * s)], (58, 64, 80), 6)
    line(d, [(x - 250 * s, y - 50 * s), (x + 250 * s, y - 50 * s)], 8 * s, (190, 60, 50))
    c.poly(d, [(x - 200 * s, y - 70 * s), (x - 200 * s, y - 170 * s), (x - 60 * s, y - 170 * s), (x - 60 * s, y - 70 * s)], (80, 86, 100), 5)
    for k in range(3): rrect(d, x - 186 * s + k * 42 * s, y - 150 * s, x - 160 * s + k * 42 * s, y - 128 * s, r=3, fill=(250, 210, 120), w=2)
    line(d, [(x + 60 * s, y - 70 * s), (x + 60 * s, y - 250 * s)], 7 * s, INK)
    on = 0.6 + 0.4 * math.sin(t * 6)
    circ(d, x + 60 * s, y - 256 * s, 14 * s, fill=(255, 255, 240), w=3)
    circ(d, x + 230 * s, y - 86 * s, 14 * s, fill=(int(200 + 55 * on), 40, 40), w=3)

def fog_band(d, y, t, a=110, x0=-200, x1=1400):
    for k in range(6):
        x = x0 + (k * 260 + t * 40) % (x1 - x0)
        d.ellipse([P(x - 260), P(y - 50 + 14 * math.sin(k)), P(x + 260), P(y + 50)], fill=(170, 186, 200, a))

def mullions(d, M, y0=120, y1=1230):
    """Redraw the lantern's iron frame over anything seen through the glass (so the ship stays outside)."""
    for bx in (270, 540, 810):
        (ax, ay), (bx2, by) = M(bx - 14, y0), M(bx + 14, y1)
        d.rectangle([P(ax), P(ay), P(bx2), P(by)], fill=FR)
    (ax, ay), (bx2, by) = M(0, 1230), M(1080, 1300)
    d.rectangle([P(ax), P(ay), P(bx2), P(by)], fill=FR)

def outside(d, M, x, y, s, t, clip_x1=1080):
    """The ship and fog beyond the glass (background coords x, y)."""
    sx, sy = M(x, y)
    ship(d, sx, sy, t, s)
    fog_band(d, M(0, 1150)[1], t, 70)

def lever(d, x, y, on):
    """A brass switch box on the lamp pedestal; the handle up = on, down = off."""
    rrect(d, x - 40, y - 50, x + 40, y + 50, r=8, fill=(150, 112, 58), w=6)
    a = math.radians(-40 if on else 40)
    line(d, [(x, y), (x + 70 * math.sin(a), y - 70 * math.cos(a) * (1 if on else -1))], 12)
    circ(d, x + 70 * math.sin(a), y - 70 * math.cos(a) * (1 if on else -1), 14, fill=RED, w=5)

def key(d, x, y, k, s=1.0):
    """The big brass lamp key."""
    if k <= 0.05: return
    s *= k
    circ(d, x, y, 34 * s, fill=(214, 168, 70), w=7 * s); circ(d, x, y, 13 * s, fill=(60, 50, 40), w=4 * s)
    line(d, [(x + 30 * s, y), (x + 150 * s, y)], 18 * s); line(d, [(x + 30 * s, y), (x + 150 * s, y)], 9 * s, (214, 168, 70))
    for dx in (110, 140): line(d, [(x + dx * s, y), (x + dx * s, y + 30 * s)], 12 * s, (214, 168, 70))

def shards(d, M, x0, x1, y):
    for k in range(7):
        sx, sy = M(x0 + (x1 - x0) * k / 6, y + (k % 3) * 18)
        c.poly(d, [(sx, sy), (sx + 26, sy - 10 + (k % 2) * 6), (sx + 12, sy + 14)], (200, 220, 235), 3)

def crack(d, x, y, k):
    if k <= 0.05: return
    for a in range(0, 360, 40):
        r = 150 * k * (0.7 + 0.3 * ((a // 40) % 2))
        line(d, [(x, y), (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))], 5, (220, 235, 245))
    circ(d, x, y, 40 * k, fill=None, outline=(220, 235, 245), w=4)

def swimmer(d, x, y, t, s=0.6):
    """Dad, twenty years ago, swimming in the night sea: head and arms above a wave line."""
    stroke = math.sin(t * 5)
    p = dad(d, x, y, s, t, 'annoyed', la=-150 + 40 * stroke, ra=150 + 40 * stroke, look=1, young=True)
    wy = y - 300 * s
    pts = [(26, 950)] + [(xx, wy + 14 * math.sin(xx / 60 + t * 3)) for xx in range(26, 1060, 20)] + [(1054, 950)]
    c.poly(d, pts, (38, 66, 96), 0, outline=None)
    for k in range(9):
        xx = 60 + k * 120 + 20 * math.sin(t * 2 + k)
        d.arc([P(xx - 50), P(wy - 16), P(xx + 50), P(wy + 20)], 200, 340, fill=(200, 215, 230), width=P(5))
    return p

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    M = c.MAP
    if i == 0:
        # frame one: a dead man at the lamp. Dad stands by the big lens, hand on the switch, a ship's lights in the fog beyond the glass
        outside(d, M[0], 150, 1060, 0.55, t)
        mullions(d, M[0])
        on = t < pp[1]
        lx, ly = 690, 1410
        line(d, [(lx, ly + 40), (lx, 1720)], 16); line(d, [(lx - 50, 1720), (lx + 50, 1720)], 14)  # the switch post
        lever(d, lx, ly, on)
        p = dad(d, 460, 1720, 1.35, t + 0.5, 'flat', la=-10, ra=70, look=1)  # +0.5: no blink on frame one
        if not on: starburst(d, lx + 130, ly - 220, min(1, pop(t, pp[1])), 'CLICK.', (200, 210, 230))
        sign(d, 460, 980, 'LOST AT SEA, 2006', min(1, pop(t, max(0.05, pp[0]))), 46, (60, 44, 30), YEL)
        sign(d, 820, 460, '3 AM', min(1, pop(t, 0.05)), 56, (40, 44, 60), YEL)
    elif i == 1:
        # outside the lantern: up the ladder onto the gallery, then the elbow through a pane
        deck = M[0](0, 1336)[1]
        u = min(1, t / max(0.5, pp[0] - 0.4))
        lx = 150
        bot = 1850
        for yy in range(int(deck - 160), bot, 60):  # the ladder up the tower wall to the railing
            line(d, [(lx - 50, yy), (lx + 50, yy)], 10, (150, 154, 166))
        for sx in (-50, 50): line(d, [(lx + sx, deck - 200), (lx + sx, bot)], 12, (150, 154, 166))
        if u < 1:
            hale(d, lx, deck + 380 * (1 - u), 1.15, t, f, la=-160, ra=160 - 30 * math.sin(t * 8), look=1)
        else:
            k = min(1, (t - (pp[0] - 0.4)) / 0.3)
            x = lx + 260 * k
            hit = t > pp[0]
            hale(d, x, deck, 1.25, t, f, la=-20, ra=150 if hit else 110, look=1)
        cx, cy = M[0](560, 640)
        crack(d, cx, cy, min(1, pop(t, pp[0])) if t > pp[0] else 0)
        if t > pp[0]: starburst(d, cx + 160, cy - 160, min(1, pop(t, pp[0])), 'CRASH!', YEL)
        sign(d, 760, 1580, '90 FT UP', min(1, pop(t, 0.3)), 50, (40, 44, 60), WHITE)
    elif i == 2:
        # inside: glass on the floor, Hale climbing through, Dad turning from the dark lamp
        outside(d, M[0], 140, 1060, 0.5, t)
        mullions(d, M[0])
        shards(d, M[0], 40, 420, 1400)
        k = min(1, t / 0.6)
        hale(d, 120 + 140 * k, 1740, 1.3, t, f, la=-30, ra=40, look=1)
        dad(d, 760, 1720, 1.35, t, 'flat', la=-20, ra=20, look=-1)
        if pp[0] <= t < pp[1]: sign(d, 760, 880, '20 YEARS OLDER', min(1, pop(t, pp[0])), 50, (40, 44, 60), WHITE)
        if t >= pp[1]: starburst(d, 760, 860, min(1, pop(t, pp[1])), 'ALIVE.', YEL)
    elif i == 3:
        # top: the night he went over, twenty years ago; he swims for the rocks. bottom: Dad telling it
        swimmer(d, 540, 820, t, 0.8)
        fog_band(d, 380, t, 60)
        sign(d, 880, 420, '2006', min(1, pop(t, pp[0])), 50, (60, 44, 30), YEL)
        if t > pp[1]: sign(d, 260, 440, 'HE SWAM.', min(1, pop(t, pp[1])), 50, RED, WHITE)
        dad(d, 560, 1790, 1.4, t, 'worried', la=-20, ra=40, look=0)
    elif i == 4:
        # the ship much closer now, its lights filling the left panes; Hale points at the lamp, begging
        k = min(1, t / T['dur'])
        outside(d, M[0], 260 + 40 * k, 1120, 0.85 + 0.1 * k, t)
        mullions(d, M[0])
        if t > pp[0]: starburst(d, 300, 620, min(1, pop(t, pp[0])), 'HOOOONK!', YEL)
        if t > pp[1]: sign(d, 800, 470, 'CLOSER.', min(1, pop(t, pp[1])), 56, (40, 44, 60), WHITE)
        pleading = t > pp[2]
        hale(d, 250, 1740, 1.3, t, f, la=-20 if not pleading else -40, ra=110 if pleading else 30, look=1)
        dad(d, 820, 1720, 1.3, t, 'flat', la=-20, ra=20, look=-1)
    elif i == 5:
        # top: twenty years ago, the ship that left him in the sea (implied only: a splash by the hull). bottom: Dad, cold
        ship(d, 540, 640, t, 1.15)
        fog_band(d, 680, t, 70)
        sign(d, 880, 420, '2006', min(1, pop(t, pp[0])), 50, (60, 44, 30), YEL)
        if t > pp[1]: starburst(d, 820, 760, min(1, pop(t, pp[1])), 'SPLASH', (200, 220, 240))
        crossed = t > pp[2]
        dad(d, 540, 1790, 1.4, t, 'annoyed', la=-20 if not crossed else 60, ra=20 if not crossed else -60)
        if crossed: sign(d, 540, 1120, 'LET IT COME.', min(1, pop(t, pp[2])), 56, RED, WHITE)
    else:
        # the key in his hand; the ship's lights right outside now
        outside(d, M[0], 280, 1160, 1.0, t)
        mullions(d, M[0])
        hp = hale(d, 300, 1740, 1.3, t, f, la=-20, ra=60, look=1)
        dad(d, 790, 1720, 1.3, t, 'flat', la=-60, ra=20, look=-1)
        kx, ky = hp['rh']
        key(d, kx + 10, ky - 10, min(1, pop(t, pp[0])) if t > pp[0] else 0, 1.0)
        if t > pp[1] and t < g[-1]['t1'] + 0.3: sign(d, 760, 640, 'YOUR CHOICE.', min(1, pop(t, pp[1])), 54, (40, 44, 60), YEL)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .3), (0, .9), (1, .3), (1, .9), (2, .5), (2, .95), (3, .5), (3, .95), (4, .5), (4, .95), (5, .5), (5, .95), (6, .5), (6, .99)])
