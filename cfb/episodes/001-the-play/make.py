"""College football channel, episode 1: The Play (Cal vs Stanford, Nov 20, 1982). Usage: make.py preview | render [--force]
Same comic engine as Plot Twist Comics. New helpers: player (helmet + number), band member (shako + trombone), ball, goalposts,
scoreboard, flag, referee. No team logos or wordmarks: teams are named in captions and shown by jersey colour only."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6
PART, HOOK, END_CARD, END_Y, END_SIZE = 1, ['5 LATERALS.', 'A BAND. A TROMBONE.'], 'WERE THE LATERALS LEGAL?', 1560, 52
TAGS = ['THE PLAY'] * 11
SCENES = [
    [('excited', 'Five laterals, a marching band, and a trombone.'), ('excited', 'This is the craziest ending in college football history.')],
    [('dramatic', 'November 20th, 1982.'), ('dramatic', 'Stanford versus Cal.')],
    [('nervous', 'Stanford kicks a field goal with seconds left and leads 20 to 19.')],
    [('laughing', "Stanford's team rushes the field to celebrate, and gets a penalty.")],
    [('excited', 'So Stanford squib kicks.'), ('excited', 'Cal grabs it.')],
    [('excited', 'Lateral. Lateral. Lateral. Lateral.')],
    [('shocked', 'But the Stanford band thinks the game is over, and marches onto the field.')],
    [('excited', 'Fifth lateral!'), ('excited', 'Kevin Moen weaves through the band, into the end zone,'), ('laughing', 'and flattens a trombone player.')],
    [('excited', 'Touchdown.'), ('excited', 'Cal wins 25 to 20.')],
    [('amused', "It was John Elway's last regular season game at Stanford.")],
    [('dramatic', 'And Stanford fans still swear two of those laterals were illegal.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
FIELD = 'football_field'
CAL, CAL_H, STAN, STAN_H = (36, 66, 150), (232, 184, 46), (172, 30, 40), (245, 245, 245)
BAND, BAND_P, BRASS = (172, 30, 40), (240, 240, 236), (226, 182, 70)
BALL, BALL_D = (150, 86, 44), (100, 54, 26)

# ---------- helpers ----------
def player(d, x, y, s, team, num, t, f='smile', **kw):
    """A player: tee in team colour, light pants, helmet shell over the hair (above the brows, so the face reads), number on the chest."""
    jersey, helm, pants = (CAL, CAL_H, CAL_H) if team == 'cal' else (STAN, STAN_H, (236, 236, 230))
    r = c.guy(d, x, y, s=s, t=t, face=f, shirt=jersey, top='tee', pants=pants, **kw)
    hx, hy = r['head']; hr = 84 * s
    d.chord([P(hx - hr * 1.1), P(hy - 28 * s - hr * 1.12), P(hx + hr * 1.1), P(hy - 28 * s + hr * 1.12)], 180, 360, fill=helm, outline=INK, width=P(8 * s))
    if team == 'cal': line(d, [(hx, hy - 28 * s - hr * 1.1), (hx, hy - 30 * s)], 10 * s, CAL)
    ctext(d, hx + kw.get('lean', 0) * 0.6, hy + hr * 0.8 + 80 * s, str(num), 46 * s, WHITE)
    return r

def bandie(d, x, y, s, t, f='smile', horn=True, **kw):
    """A marching-band member: red jacket, white trousers, tall white shako with a plume; a trombone held out to the side (never across the face)."""
    r = c.guy(d, x, y, s=s, t=t, face=f, shirt=BAND, top='shirt', pants=BAND_P, hair='buzz', **kw)
    hx, hy = r['head']; hr = 84 * s
    rrect(d, hx - hr * 0.62, hy - hr * 1.9, hx + hr * 0.62, hy - hr * 0.72, r=6 * s, fill=WHITE, w=7 * s)
    line(d, [(hx - hr * 0.7, hy - hr * 0.78), (hx + hr * 0.7, hy - hr * 0.78)], 10 * s, INK)
    c.poly(d, [(hx - 10 * s, hy - hr * 1.9), (hx + 10 * s, hy - hr * 1.9), (hx + 4 * s, hy - hr * 2.5), (hx - 6 * s, hy - hr * 2.45)], RED, 4 * s)
    if horn:
        side = kw.get('look', 1) or 1
        x0, y0 = hx + side * hr * 1.05, hy + hr * 0.4
        line(d, [(x0, y0), (x0 + side * 190 * s, y0 - 6 * s)], 9 * s, BRASS)
        line(d, [(x0 + side * 40 * s, y0 + 22 * s), (x0 + side * 170 * s, y0 + 18 * s)], 7 * s, BRASS)
        c.poly(d, [(x0 + side * 190 * s, y0 - 6 * s), (x0 + side * 240 * s, y0 - 34 * s), (x0 + side * 240 * s, y0 + 22 * s)], BRASS, 5 * s)
    return r

def ball(d, x, y, s=1.0, ang=0.0):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pts = [(x + 38 * s * math.cos(u) * ca - 22 * s * math.sin(u) * sa, y + 38 * s * math.cos(u) * sa + 22 * s * math.sin(u) * ca)
           for u in [k * math.pi / 16 for k in range(32)]]
    c.poly(d, pts, BALL, 5 * s)
    line(d, [(x - 14 * s * ca, y - 14 * s * sa), (x + 14 * s * ca, y + 14 * s * sa)], 4 * s, WHITE)
    for k in (-8, 0, 8): line(d, [(x + k * s * ca - 6 * s * sa, y + k * s * sa + 6 * s * ca), (x + k * s * ca + 6 * s * sa, y + k * s * sa - 6 * s * ca)], 3 * s, WHITE)

def goalposts(d, x, y, s=1.0):
    line(d, [(x, y), (x, y - 160 * s)], 16 * s, (240, 214, 60)); line(d, [(x - 180 * s, y - 160 * s), (x + 180 * s, y - 160 * s)], 14 * s, (240, 214, 60))
    for sx in (-1, 1): line(d, [(x + sx * 180 * s, y - 160 * s), (x + sx * 180 * s, y - 520 * s)], 12 * s, (240, 214, 60))

def board(d, x, y, rows, k=1.0, note=None):
    """Scoreboard: rows of (team, score)."""
    if k <= 0.05: return
    w, h = 560 * k, (80 + 90 * len(rows) + (60 if note else 0)) * k
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=16 * k, fill=(24, 26, 36), w=8 * k)
    for j, (team, sc) in enumerate(rows):
        yy = y - h / 2 + (70 + j * 90) * k
        ctext(d, x - 120 * k, yy, team, 54 * k, WHITE); ctext(d, x + 190 * k, yy, sc, 64 * k, (255, 200, 60))
    if note: ctext(d, x, y + h / 2 - 50 * k, note, 40 * k, (255, 90, 70))

def flag(d, x, y, k):
    if k <= 0.05: return
    c.poly(d, [(x - 40 * k, y - 30 * k), (x + 40 * k, y - 36 * k), (x + 36 * k, y + 30 * k), (x - 44 * k, y + 26 * k)], (250, 214, 40), 5 * k)
    circ(d, x - 30 * k, y - 26 * k, 10 * k, fill=(250, 214, 40), w=4 * k)

def ref(d, x, y, s, t, f, **kw):
    """Referee: striped shirt (black stripes over white), black pants."""
    r = c.guy(d, x, y, s=s, t=t, face=f, shirt=WHITE, top='tee', pants=(30, 30, 34), hair='bald', **kw)
    hx, hy = r['head']; n0 = hy + 84 * s * 0.8
    for j in range(-2, 3): line(d, [(hx + j * 15 * s, n0 + 14 * s), (hx + j * 15 * s, n0 + 150 * s)], 6 * s, INK)
    return r

def jersey(d, x, y, k, num='7'):
    """A red jersey on a hanger (no name on it)."""
    if k <= 0.05: return
    s = k
    line(d, [(x - 120 * s, y - 230 * s), (x, y - 300 * s), (x + 120 * s, y - 230 * s)], 8 * s, (120, 120, 130))
    c.poly(d, [(x - 130 * s, y - 230 * s), (x - 240 * s, y - 130 * s), (x - 190 * s, y - 70 * s), (x - 130 * s, y - 120 * s), (x - 130 * s, y + 230 * s),
               (x + 130 * s, y + 230 * s), (x + 130 * s, y - 120 * s), (x + 190 * s, y - 70 * s), (x + 240 * s, y - 130 * s), (x + 130 * s, y - 230 * s),
               (x + 50 * s, y - 230 * s), (x, y - 190 * s), (x - 50 * s, y - 230 * s)], STAN, 8 * s)
    ctext(d, x, y + 20 * s, num, 220 * s, WHITE)

# ---------- this episode ----------
def panels(i, t, T):
    if i == 1: return [(TOP, 'speed', (40, 34, 60), (58, 50, 84)), (BOT, FIELD, (540, 1300), None, 1.1)]
    if i == 4: return [(TOP, FIELD, (540, 1100), None, 1.1), (BOT, FIELD, (540, 1500), None, 1.15)]
    if i == 8: return [(TOP, FIELD, (540, 1300), None, 1.1), (BOT, 'speed', (40, 34, 60), (58, 50, 84))]
    if i == 9: return [(ONE, 'speed', (70, 30, 36), (96, 42, 48))]
    return [(ONE, FIELD, (540, 1000), None, 1.05)]

def pops(i, T):
    g = T['segs']; W_ = lambda s, n: g[s]['words'][n][0]
    return [lambda: [W_(0, 0), W_(0, 3), W_(0, 7), W_(1, 3)],                 # five, marching, trombone, craziest
            lambda: [W_(0, 0), W_(1, 0), W_(1, 2)],                           # november, stanford, cal
            lambda: [W_(0, 1), W_(0, 4), W_(0, 9)],                           # kicks, goal, leads
            lambda: [W_(0, 2), W_(0, 10)],                                    # rushes, penalty
            lambda: [W_(0, 2), W_(1, 1)],                                     # squib, grabs
            lambda: [W_(0, j) for j in range(4)],                             # lateral x4
            lambda: [W_(0, 3), W_(0, 11)],                                    # band, marches
            lambda: [W_(0, 0), W_(1, 2), W_(1, 7), W_(2, 1)],                 # fifth, weaves, end zone, flattens
            lambda: [W_(0, 0), W_(1, 1)],                                     # touchdown, wins
            lambda: [W_(0, 4), W_(0, 6)],                                     # last, regular season
            lambda: [W_(0, 4), W_(0, 9)]][i]()                                # swear, illegal

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(0.05, 'whoosh')], 2: lambda: [(pp[0], 'step')], 7: lambda: [(pp[3], 'step')], 8: lambda: [(0.05, 'whoosh')]}.get(i, list)()

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the runner barrels into the end zone and flattens a trombone player; the band marches behind
        for j, bx in enumerate((120, 520, 900)):
            bandie(d, bx, 1180 + 60 * (j % 2), 0.7, t + j, 'o', look=1, ll=-6 + 10 * math.sin(t * 6 + j), rl=6 - 10 * math.sin(t * 6 + j))
        fall = min(1, t / 0.6)
        bandie(d, 800, 1680, 1.0, t, 'o', look=-1, lean=-10 - 40 * fall, la=-150, ra=-160, ll=-30, rl=40)
        r = player(d, 360 + 60 * fall, 1720, 1.15, 'cal', 26, t, 'big', look=1, lean=22, la=60, ra=-60, ll=-30, rl=30)
        ball(d, r['lh'][0] + 10, r['lh'][1] - 10, 1.1, ang=-30)
        starburst(d, 320, 1000, min(1, pop(t, -0.2)) * 0.7, 'BAM!')
        if t > pp[3]: sign(d, 540, 520, 'CRAZIEST ENDING EVER?', min(1, pop(t, pp[3])), 54, YEL, INK)
    elif i == 1:
        if t > pp[0]: sign(d, 540, 560, 'NOV 20, 1982', min(1, pop(t, pp[0])), 96, YEL, INK)
        if t > pp[0] + 0.4: sign(d, 540, 760, 'THE BIG GAME', min(1, pop(t, pp[0] + 0.4)), 56, RED, WHITE)
        player(d, 300, 1760, 1.1, 'stan', 7, t, 'annoyed', look=1, la=-40, ra=40)
        player(d, 780, 1760, 1.1, 'cal', 26, t, 'annoyed', look=-1, la=-40, ra=40)
        starburst(d, 540, 1300, min(1, pop(t, pp[1])) * 0.6, 'VS')
    elif i == 2:
        goalposts(d, 540, 900, 1.0)
        u = 0 if t < pp[0] else min(1, (t - pp[0]) / 1.2)
        player(d, 300, 1760, 1.1, 'stan', 5, t, f, look=1, lean=8, la=-60, ra=70, rl=-50 if t > pp[0] else 6)
        if u < 1: ball(d, 400 + 140 * u, 1600 - 1100 * u + 500 * u * u, 1.0 - 0.5 * u, ang=720 * u)
        if t > pp[1]: starburst(d, 820, 420, min(1, pop(t, pp[1])) * 0.7, 'GOOD!')
        if t > pp[2]: board(d, 760, 1240, [('STAN', '20'), ('CAL', '19')], min(1, pop(t, pp[2])), 'SECONDS LEFT')
    elif i == 3:
        for j, x in enumerate((180, 420, 660, 900)):
            hop = abs(math.sin(t * 7 + j)) * 60 if t > pp[0] else 0
            player(d, x, 1720 - hop - (j % 2) * 40, 0.9, 'stan', (5, 7, 12, 33)[j], t + j, 'big', la=-150, ra=150)
        if t > pp[1]:
            k = min(1, pop(t, pp[1])); u = min(1, (t - pp[1]) / 0.4)
            flag(d, 900 - 300 * u, 600 + 300 * u, k * 1.6)
            sign(d, 540, 1000, 'PENALTY!', k, 80, YEL, INK)
    elif i == 4:
        u = min(1, t / max(0.1, pp[1]))
        player(d, 260, 900, 0.85, 'stan', 5, t, 'smile', look=1, la=-40, ra=40, rl=-60)
        bx = 380 + 600 * u; by = 860 - abs(math.sin(u * math.pi * 3)) * 120 * (1 - u)
        if t < pp[1]: ball(d, bx, by, 0.8, ang=900 * u)
        if t > pp[0]: sign(d, 760, 520, 'SQUIB KICK', min(1, pop(t, pp[0])), 54, YEL, INK)
        r = player(d, 540, 1740, 1.2, 'cal', 26, t, 'o' if t < pp[1] + 0.3 else 'big', look=0, la=-50, ra=50)
        if t > pp[1]: ball(d, (r['lh'][0] + r['rh'][0]) / 2, r['lh'][1] + 10, 1.1)
    elif i == 5:
        spots = [(200, 1700), (460, 1420), (760, 1650), (420, 1120), (820, 1280)]
        nums = (26, 4, 32, 4, 9)  # Moen, Rodgers, Garner, Rodgers again, Ford (numbers illustrative)
        for j, (x, y) in enumerate(spots):
            if j == 3: continue  # Rodgers takes it twice: one figure
            player(d, x, y, 0.85, 'cal', nums[j], t + j, 'big' if j <= sum(t > p for p in pp) else 'smile', look=1 if x < 540 else -1, la=-60, ra=60)
        n = sum(t > p for p in pp)
        path = [spots[0], spots[1], spots[2], spots[1], spots[4]]
        a = path[max(0, n - 1)] if n else spots[0]; b = path[n] if n < len(path) else path[-1]
        u = min(1, (t - (pp[n - 1] if n else 0)) / 0.35) if n else 0
        ball(d, a[0] + (b[0] - a[0]) * u, a[1] - 200 * 0.85 + (b[1] - a[1]) * u - 120 * math.sin(u * math.pi), 0.9, ang=600 * u)
        for j in range(n): starburst(d, 160 + j * 240, 480, min(1, pop(t, pp[j])) * 0.55, str(j + 1))
    elif i == 6:
        for j in range(5):
            x = 1150 - 480 * min(1, max(0, (t - pp[1] + 1.2 + j * 0.1) / 2.0)) + j * 170 - 360
            bandie(d, x, 1500 + (j % 2) * 220, 0.8, t + j, 'big', look=-1, horn=j % 2 == 1, ll=-6 + 12 * math.sin(t * 7 + j), rl=6 - 12 * math.sin(t * 7 + j))
        player(d, 140, 1120, 0.6, 'cal', 9, t, 'o', look=1, lean=16)
        if t > pp[0]: sign(d, 540, 560, 'THE BAND IS ON THE FIELD!', min(1, pop(t, pp[0])), 52, RED, WHITE)
    elif i == 7:
        u = 0 if t < pp[1] else min(1, (t - pp[1]) / max(0.1, pp[3] - pp[1]))
        rx, ry = 160 + 560 * u + 80 * math.sin(u * 9), 1180 + 520 * u
        hit = t > pp[3]
        for j, (bx, by) in enumerate([(600, 1200), (180, 1560), (900, 1400)]):
            if hit and j == 0: continue  # make room for the BAM over the collision
            bandie(d, bx, by, 0.75, t + j, 'o', look=1 if bx < rx else -1)
        hit = t > pp[3]
        bandie(d, 880, 1760, 0.95, t, 'o', look=-1, lean=-50 if hit else 0, la=-150 if hit else -20, ra=-160 if hit else 20, ll=-30 if hit else -6, rl=40 if hit else 6)
        r = player(d, min(rx, 600), ry, 1.0, 'cal', 26, t, 'big', look=1, lean=20, la=60, ra=-60, ll=-30 * math.sin(t * 12), rl=30 * math.sin(t * 12))
        ball(d, r['lh'][0] + 8, r['lh'][1] - 8, 0.95, ang=-30)
        if t > pp[0]: starburst(d, 820, 520, min(1, pop(t, pp[0])) * 0.6, '5!')
        if t > pp[2]: sign(d, 300, 640, 'END ZONE', min(1, pop(t, pp[2])), 56, YEL, INK)
        if hit: starburst(d, 640, 1060, min(1, pop(t, pp[3])) * 0.9, 'BAM!')
    elif i == 8:
        for j, x in enumerate((240, 540, 840)):
            player(d, x, 990 - abs(math.sin(t * 7 + j)) * 40, 0.8, 'cal', (26, 4, 9)[j], t + j, 'big', la=-150, ra=150)
        starburst(d, 540, 460, min(1, pop(t, pp[0])) * 0.9, 'TOUCHDOWN!')
        board(d, 540, 1420, [('CAL', '25'), ('STAN', '20')], min(1, pop(t, 0.15)), 'FINAL')
    elif i == 9:
        jersey(d, 540, 1100, min(1, pop(t, 0.1)), '7')
        if t > pp[0]: sign(d, 540, 520, 'LAST REGULAR', min(1, pop(t, pp[0])), 62, YEL, INK)
        if t > pp[1]: sign(d, 540, 640, 'SEASON GAME', min(1, pop(t, pp[1])), 62, YEL, INK)
    else:
        for j, x in enumerate((180, 400)):
            player(d, x, 1460, 0.8, 'stan', (5, 12)[j], t + j, 'annoyed', look=1, la=-140 + 30 * math.sin(t * 8 + j), ra=40)
        ref(d, 780, 1460, 0.95, t, 'worried', look=0, la=-120, ra=120)
        if t > pp[0]: sign(d, 300, 560, 'ILLEGAL!', min(1, pop(t, pp[0])), 64, RED, WHITE)
        if t > pp[1]: sign(d, 780, 700, '...OR LEGAL?', min(1, pop(t, pp[1])), 56, YEL, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .9), (2, .9), (3, .9), (4, .9), (5, .9), (6, .9), (7, .5), (7, .95), (8, .9), (9, .9), (10, .7), (10, .99)])
