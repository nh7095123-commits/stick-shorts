# ---------- scenes ----------
PART = int(HERE.rsplit('-p', 1)[1])  # folder name ends in -p1, -p2 or -p3
NIGHT, SNOW, DAY = (30, 34, 66), (236, 240, 248), (150, 205, 245)
GREEN, PURPLE, BROWN = (60, 168, 96), (150, 100, 200), (176, 112, 64)
BULBS = [RED, YEL, (90, 210, 120), (90, 160, 255)]
BASE = GROUND - 46
STARS = [((i * 397) % 1040 + 20, (i * 211) % 560 + 430) for i in range(26)]


def sky(d, col, stars=True):
    d.rectangle([0, 0, W * S, H * S], fill=col)
    if stars:
        for x, y in STARS: circ(d, x, y, 4, fill=(235, 235, 200), outline=None, w=0)
    d.rectangle([0, P(BASE), W * S, H * S], fill=SNOW)
    line(d, [(-20, BASE), (W + 20, BASE)], 10)
    SH[0] = (196, 204, 222)


def house(d, cx, wall, roof, lit=True, w=330, h=250):
    x0, x1, top = cx - w / 2, cx + w / 2, BASE - h
    rrect(d, x0, top, x1, BASE, r=6, fill=wall)
    d.polygon([(P(x0 - 30), P(top)), (P(cx), P(top - 150)), (P(x1 + 30), P(top))], fill=roof, outline=INK, width=P(10))
    rrect(d, cx - 40, BASE - 130, cx + 40, BASE, r=6, fill=dark(wall, 0.7))
    rrect(d, x0 + 30, top + 40, x0 + 120, top + 120, r=6, fill=(255, 220, 120) if lit else (60, 64, 90))
    return top


def bulbs(d, x0, x1, y, t, on=1.0, sag=34, n=9):
    pts = [(x0 + (x1 - x0) * k / (n - 1), y + sag * math.sin(math.pi * k / (n - 1))) for k in range(n)]
    line(d, pts, 5)
    for k, (x, yy) in enumerate(pts):
        col = BULBS[(k + int(t * 4)) % 4] if on else (70, 70, 80)
        circ(d, x, yy + 16, 13, fill=col, w=5)


def roof_lights(d, cx, top, t, on=1.0, w=330):
    bulbs(d, cx - w / 2 - 20, cx, top - 140, t, on, sag=-60, n=6)
    bulbs(d, cx, cx + w / 2 + 20, top - 140, t, on, sag=-60, n=6)
    bulbs(d, cx - w / 2, cx + w / 2, top + 6, t, on)


def snowman(d, x, k=1.0, s=1.0, sing=False, t=0):
    if k <= 0.05: return
    s *= k
    for r, y in ((70, 70), (52, 182), (40, 268)):
        circ(d, x, BASE - y * s, r * s, fill=WHITE, w=9 * s)
    hy = BASE - 268 * s
    for sx in (-14, 14): circ(d, x + sx * s, hy - 6 * s, 6 * s, fill=INK, outline=None, w=0)
    d.polygon([(P(x), P(hy + 4 * s)), (P(x + 34 * s), P(hy + 10 * s)), (P(x), P(hy + 14 * s))], fill=ORANGE)
    if sing: circ(d, x, hy + 24 * s, (8 + 3 * math.sin(t * 9)) * s, fill=INK, outline=None, w=0)
    else: d.arc([P(x - 14 * s), P(hy + 10 * s), P(x + 14 * s), P(hy + 28 * s)], 20, 160, fill=INK, width=P(5 * s))
    rrect(d, x - 34 * s, hy - 70 * s, x + 34 * s, hy - 34 * s, r=4, fill=INK, outline=None, w=0)
    line(d, [(x - 50 * s, hy - 34 * s), (x + 50 * s, hy - 34 * s)], 9 * s)


def reindeer(d, x, s=1.0, glow=False, k=1.0, face=-1):
    if k <= 0.05: return
    s *= k
    c = (255, 230, 120) if glow else (200, 150, 100)
    if glow: circ(d, x, BASE - 190 * s, 230 * s, fill=(70, 70, 110), outline=None, w=0)
    for dx in (-80, -40, 40, 80): line(d, [(x + dx * s, BASE - 120 * s), (x + dx * s, BASE)], 11 * s)
    d.ellipse([P(x - 120 * s), P(BASE - 210 * s), P(x + 120 * s), P(BASE - 100 * s)], fill=c, outline=INK, width=P(10 * s))
    nx = x + face * 100 * s
    line(d, [(nx, BASE - 180 * s), (nx + face * 30 * s, BASE - 290 * s)], 14 * s)
    hx, hy = nx + face * 44 * s, BASE - 310 * s
    circ(d, hx, hy, 40 * s, fill=c, w=9 * s)
    circ(d, hx + face * 40 * s, hy + 6 * s, 12 * s, fill=RED, outline=None, w=0)
    circ(d, hx + face * 8 * s, hy - 8 * s, 6 * s, fill=INK, outline=None, w=0)
    for sx in (-1, 1):
        line(d, [(hx + sx * 16 * s, hy - 34 * s), (hx + sx * 40 * s, hy - 100 * s), (hx + sx * 70 * s, hy - 120 * s)], 8 * s)
        line(d, [(hx + sx * 34 * s, hy - 80 * s), (hx + sx * 64 * s, hy - 82 * s)], 8 * s)


def gingerbread(d, x, s=1.0, k=1.0):
    if k <= 0.05: return
    s *= k
    c = BROWN
    for dx in (-30, 30): line(d, [(x, BASE - 110 * s), (x + dx * 2 * s, BASE)], 34 * s, c)
    for dx in (-1, 1): line(d, [(x, BASE - 190 * s), (x + dx * 110 * s, BASE - 220 * s)], 34 * s, c)
    d.ellipse([P(x - 60 * s), P(BASE - 250 * s), P(x + 60 * s), P(BASE - 90 * s)], fill=c)
    circ(d, x, BASE - 300 * s, 56 * s, fill=c, outline=None, w=0)
    for sx in (-20, 20): circ(d, x + sx * s, BASE - 310 * s, 7 * s, fill=WHITE, outline=None, w=0)
    for y in (150, 190, 230): circ(d, x, BASE - y * s, 8 * s, fill=WHITE, outline=None, w=0)


def notes(d, x, y, t, n=3, col=YEL):
    for k in range(n):
        u = (t * 0.6 + k / n) % 1
        nx, ny = x + 60 * math.sin(u * 6 + k) + k * 50, y - 260 * u
        circ(d, nx, ny, 16, fill=col, w=6)
        line(d, [(nx + 14, ny), (nx + 14, ny - 60), (nx + 40, ny - 46)], 6)


def sign(d, x, y, txt, k=1, size=48, col=WHITE, txt_col=INK):
    if k <= 0.05: return
    w = tw(txt, size * k) / 2 + 30 * k
    rrect(d, x - w, y - size * k * 0.8, x + w, y + size * k * 0.8, r=14 * k, fill=col, w=8 * k)
    text(d, x, y, txt, size * k, txt_col)


def bubble_lines(d, cx, cy, lines, k, size=46):
    if k <= 0.05: return
    w = max(tw(s, size * k) for s in lines) / 2 + 40 * k
    h = (len(lines) * size * 1.25 * k) / 2 + 30 * k
    d.polygon([(P(cx + 30 * k), P(cy + h - 6)), (P(cx + 70 * k), P(cy + h + 60 * k)), (P(cx - 20 * k), P(cy + h - 6))], fill=WHITE, outline=INK, width=P(9))
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=40 * k, fill=WHITE, w=9)
    d.polygon([(P(cx + 22 * k), P(cy + h - 12)), (P(cx + 60 * k), P(cy + h + 40 * k)), (P(cx - 12 * k), P(cy + h - 12))], fill=WHITE)
    for j, s in enumerate(lines):
        text(d, cx, cy + (j - (len(lines) - 1) / 2) * size * 1.25 * k, s, size * k)


def end_card(d, txt, k):
    if k <= 0.05: return
    sign(d, 540, 560, txt, k, 72, RED, WHITE)


def eyes(d, x, y, look=0, s=1.0):
    for sx in (-14, 14):
        circ(d, x + sx * s, y, 11 * s, fill=WHITE, outline=None, w=0)
        circ(d, x + sx * s + look * 4 * s, y, 5 * s, fill=INK, outline=None, w=0)


def glow(d, x, y, r, col):
    for k in range(6, 0, -1):
        rr = r * k / 6
        c = tuple(int(a + (b - a) * (1 - k / 6)) for a, b in zip((24, 24, 36), col))
        circ(d, x, y, rr, fill=c, outline=None, w=0)


SCENES_BY_PART = {
    1: [
        [("My new neighbor Greg put up so many Christmas lights, my bedroom glows at three in the morning.",) * 2],
        [("I asked nicely if he could turn them off at midnight.",) * 2, ('He said,', 'He said:'),
         ("festive spirit doesn't have a bedtime.", '"Festive spirit doesn\'t have a bedtime."')],
        [("Okay, Greg.",) * 2],
        [("That weekend, I bought one inflatable snowman.",) * 2, ("Just one.",) * 2,
         ("But I put it right in front of his driveway camera.",) * 2],
        [("He sent me a photo of it with three question marks.",) * 2, ("I sent back a photo of my bedroom, glowing.",) * 2],
        [("The next morning, there were two new inflatables in his yard.",) * 2, ("And they were pointed at my house.",) * 2],
    ],
    2: [
        [("So my neighbor Greg and I were in a Christmas lights war.",) * 2],
        [("By Wednesday, Greg had a twelve-foot glowing reindeer.",) * 2],
        [("By Thursday, I had a snowman choir that sang every hour.",) * 2],
        [("The whole street started taking sides.",) * 2, ("Mrs. Patel brought hot chocolate to my yard.",) * 2,
         ("The kid across the street drew us a scoreboard.",) * 2],
        [("Greg added a light show synced to music.",) * 2, ("I added a fog machine.",) * 2],
        [("Then on Friday night, every light on the block flickered...",) * 2, ("and went out.",) * 2,
         ("The whole street went dark.",) * 2, ("And everyone turned and looked at us.",) * 2],
    ],
    3: [
        [("So Greg and I had blown the power on the entire street.",) * 2,
         ("We stood in the dark while the whole block stared at us.",) * 2],
        [("Then Mrs. Patel lit a candle.",) * 2, ("The kid brought out a flashlight.",) * 2, ("Somebody started singing.",) * 2],
        [("And for the first time all week, the street was quiet...",) * 2, ("and kind of beautiful.",) * 2],
        [("Greg looked at me and said:",) * 2, ('"Midnight?"',) * 2, ("I said:",) * 2, ('"Midnight."',) * 2],
        [("Now his lights go off at twelve,",) * 2, ("my snowmen only sing at noon,",) * 2, ("and the scoreboard says it's a tie.",) * 2],
        [("The snowman choir lives in his garage now, though.",) * 2, ("He asked to keep it.",) * 2],
    ],
}


def pops(i, T):
    """Moments something pops on screen; also where the pop sound goes."""
    g = T['segs']
    if PART == 1: return [[], [g[3]['t0']], [], [g[0]['last'], g[1]['last']], [g[0]['last'], g[1]['last']], [g[0]['last'], g[1]['t1'] + 0.1]][i]
    if PART == 2: return [[0.3], [g[0]['last'] - 0.6], [g[0]['words'][5][0]], [g[1]['t0'], g[2]['last']], [g[1]['last']], [g[3]['t0'], g[3]['t1'] + 0.1]][i]
    return [[g[1]['t0']], [g[0]['last'], g[1]['last']], [], [g[1]['t0'], g[3]['t0']], [g[2]['last']], [g[1]['t1'] + 0.1]][i]


def scene(d, i, t, T):
    g, pp = T['segs'], pops(i, T)
    bob = math.sin(t * 5) * 4
    getattr(sys.modules[__name__], f'p{PART}s{i}')(d, t, g, pp, bob)


# --- part 1 ---
def p1s0(d, t, g, pp, bob):
    c = BULBS[int(t * 4) % 4]
    d.rectangle([0, 0, W * S, H * S], fill=tuple(int(a * 0.8 + b * 0.2) for a, b in zip((34, 32, 58), c)))
    rrect(d, 600, 480, 960, 860, r=10, fill=c, w=12)
    line(d, [(780, 486), (780, 854)], 10); line(d, [(606, 670), (954, 670)], 10)
    rrect(d, 90, 1000, 820, 1180, r=24, fill=(120, 140, 200), w=10)
    rrect(d, 110, 920, 290, 1010, r=30, fill=WHITE, w=9)
    circ(d, 200, 900, 70, fill=WHITE, w=11)
    for sx in (-24, 24): circ(d, 200 + sx, 890, 14, fill=WHITE, w=5); circ(d, 200 + sx, 890, 6, fill=INK, outline=None, w=0)
    line(d, [(184, 932), (216, 932)], 6)
    rrect(d, 120, 1040, 820, 1200, r=24, fill=(90, 110, 180), w=10)
    rrect(d, 860, 1060, 1010, 1200, r=8, fill=(110, 80, 60), w=9)
    rrect(d, 880, 990, 990, 1060, r=8, fill=INK, outline=None, w=0)
    text(d, 935, 1025, '3:00', 40, RED)


def p1s1(d, t, g, pp, bob):
    sky(d, NIGHT)
    house(d, 240, (220, 200, 170), (150, 70, 60), lit=False)
    top = house(d, 820, (200, 220, 200), (80, 110, 90))
    roof_lights(d, 820, top, t)
    a = fig(d, 420, GROUND, shirt=BLUE, la=-20, ra=30 + bob, look=1, face='smile', t=t)
    b = fig(d, 640, GROUND, shirt=GREEN, la=-30, ra=24, look=-1, face='smug', lean=-bob, t=t + 1)
    bubble_lines(d, 640, b['top'] - 170, ['Festive spirit', "doesn't have", 'a bedtime.'], pop(t, pp[0]))


def p1s2(d, t, g, pp, bob):
    rays(d, (88, 92, 150), (100, 104, 166), t)
    fig(d, 540, GROUND, s=1.3, shirt=BLUE, la=-6, ra=6, face='flat', t=t + 2)
    text(d, 540, 520, 'OKAY, GREG.', 96, WHITE)


def p1s3(d, t, g, pp, bob):
    sky(d, NIGHT)
    top = house(d, 840, (200, 220, 200), (80, 110, 90))
    roof_lights(d, 840, top, t)
    line(d, [(560, BASE), (560, 760)], 10)
    rrect(d, 520, 720, 600, 770, r=8, fill=(70, 70, 80), w=8)
    circ(d, 524, 745, 12, fill=RED, outline=None, w=0)
    k = min(1.05, pop(t, pp[0], 0.6))
    snowman(d, 400, k, 1.25, t=t)
    fig(d, 150, GROUND, s=0.9, shirt=BLUE, la=-20, ra=160 if t > g[1]['t0'] else 30, look=1, face='smug', t=t)
    sign(d, 400, BASE - 420, 'JUST ONE.', pop(t, pp[1]), 40)


def phone(d):
    rrect(d, 250, 430, 830, 1330, r=60, fill=(30, 30, 40), w=12)
    rrect(d, 280, 470, 800, 1290, r=36, fill=(245, 245, 250), outline=None, w=0)
    text(d, 540, 520, 'Greg (next door)', 36, INK)
    line(d, [(300, 560), (780, 560)], 4, (200, 200, 210))


def p1s4(d, t, g, pp, bob):
    rays(d, (70, 74, 120), (82, 86, 136), t)
    phone(d)
    k1, k2 = pop(t, pp[0]), pop(t, pp[1])
    if k1 > 0.05:
        rrect(d, 310, 600, 310 + 260 * k1, 600 + 240 * k1, r=20, fill=NIGHT, w=6)
        if k1 > 0.9:
            snowman(d, 440, 1, 0.42) if False else None
            circ(d, 440, 760, 40, fill=WHITE, w=5); circ(d, 440, 700, 28, fill=WHITE, w=5)
        rrect(d, 310, 860, 310 + 150 * k1, 930, r=30, fill=(225, 225, 232), outline=None, w=0)
        text(d, 310 + 75 * k1, 895, '???', 40 * k1)
    if k2 > 0.05:
        rrect(d, 770 - 260 * k2, 970, 770, 970 + 240 * k2, r=20, fill=BULBS[int(t * 4) % 4], w=6)
        if k2 > 0.9:
            rrect(d, 560, 1020, 720, 1160, r=6, fill=YEL, w=6)
            line(d, [(640, 1024), (640, 1156)], 6); line(d, [(564, 1090), (716, 1090)], 6)


def p1s5(d, t, g, pp, bob):
    sky(d, DAY, stars=False)
    house(d, 200, (220, 200, 170), (150, 70, 60), lit=False, w=300)
    house(d, 860, (200, 220, 200), (80, 110, 90), lit=False, w=300)
    reindeer(d, 610, 0.8, k=min(1, pop(t, pp[0] - 0.4)), face=-1)
    gingerbread(d, 800, 1.0, k=min(1, pop(t, pp[0] - 0.1)))
    fig(d, 360, GROUND, s=0.85, shirt=BLUE, la=-10, ra=10, look=1, face='o' if t > pp[0] else 'smile', t=t)
    end_card(d, 'PART 2 SOON', pop(t, pp[1]))


# --- part 2 ---
def p2s0(d, t, g, pp, bob):
    sky(d, NIGHT)
    for cx, wall, roof in ((230, (220, 200, 170), (150, 70, 60)), (850, (200, 220, 200), (80, 110, 90))):
        top = house(d, cx, wall, roof, w=300)
        roof_lights(d, cx, top, t + cx, w=300)
    fig(d, 400, GROUND, shirt=BLUE, la=-30, ra=40, look=1, face='smug', t=t)
    fig(d, 680, GROUND, shirt=GREEN, la=-40, ra=30, look=-1, face='smug', t=t + 1)
    sign(d, 540, 560, 'VS', pop(t, pp[0]), 90, RED, WHITE)


def p2s1(d, t, g, pp, bob):
    sky(d, NIGHT)
    k = min(1, pop(t, pp[0], 0.5))
    reindeer(d, 470, 1.6, glow=True, k=k, face=1)
    fig(d, 880, GROUND, shirt=GREEN, la=-150, ra=20, look=-1, face='smug', t=t)
    sign(d, 470, 480, '12 FT', k, 54, YEL)


def p2s2(d, t, g, pp, bob):
    sky(d, NIGHT)
    k = min(1, pop(t, pp[0], 0.5))
    for j, x in enumerate((200, 420, 640)):
        snowman(d, x, k, 1.0, sing=True, t=t + j)
        if k >= 1: notes(d, x - 30, BASE - 330, t + j * 0.3, 1)
    fig(d, 880, GROUND, shirt=BLUE, la=-140, ra=20, look=-1, face='big', t=t)


def p2s3(d, t, g, pp, bob):
    sky(d, NIGHT)
    house(d, 230, (220, 200, 170), (150, 70, 60), w=300)
    house(d, 850, (200, 220, 200), (80, 110, 90), w=300)
    fig(d, 420, GROUND, s=0.9, shirt=BLUE, la=-20, ra=20, look=1, face='smile', t=t)
    fig(d, 660, GROUND, s=0.9, shirt=GREEN, la=-20, ra=20, look=-1, face='smug', t=t + 1)
    if t >= pp[0] - 0.05:
        a = fig(d, 150, GROUND, s=0.85, shirt=PURPLE, la=-20, ra=110, look=1, face='smile', t=t + 2)
        rrect(d, a['rh'][0] - 22, a['rh'][1] - 60, a['rh'][0] + 22, a['rh'][1], r=6, fill=(140, 90, 60), w=7)
    if t >= pp[1] - 0.3:
        k = fig(d, 920, GROUND, s=0.62, shirt=YEL, la=-150, ra=150, look=-1, face='big', t=t)
        sign(d, 920, k['top'] - 70, 'GREG 3 | ME 3', pop(t, pp[1]), 34)


def p2s4(d, t, g, pp, bob):
    flash = BULBS[int(t * 6) % 4]
    sky(d, NIGHT)
    for k in range(4):
        a = math.radians(-120 + 25 * k + 20 * math.sin(t * 3 + k))
        d.polygon([(P(840), P(BASE - 300)), (P(840 + 1400 * math.cos(a) - 60), P(BASE - 300 + 1400 * math.sin(a))),
                   (P(840 + 1400 * math.cos(a) + 60), P(BASE - 300 + 1400 * math.sin(a)))], fill=dark(BULBS[(k + int(t * 6)) % 4], 0.55))
    top = house(d, 840, (200, 220, 200), (80, 110, 90), w=300)
    roof_lights(d, 840, top, t * 2, w=300)
    notes(d, 760, BASE - 480, t, 3, flash)
    fig(d, 560, GROUND, s=0.9, shirt=GREEN, la=-150, ra=150, look=1, face='big', t=t)
    k = pop(t, pp[0])
    if k > 0.05:
        for j in range(7):
            u = (t * 0.3 + j / 7) % 1
            circ(d, 60 + j * 60 + 40 * math.sin(t + j), BASE - 40 - 380 * u, (70 + 50 * u) * min(k, 1), fill=(200, 204, 220), outline=None, w=0)
        fig(d, 200, GROUND, s=0.9, shirt=BLUE, la=-150, ra=40, look=1, face='smug', t=t)


def p2s5(d, t, g, pp, bob):
    out = t >= g[1]['last'] + 0.15
    flick = g[0]['last'] - 0.2 <= t < g[1]['last'] + 0.15 and int(t * 14) % 3 == 0
    if out or flick:
        d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
        if t >= pp[0]:
            for j, (x, y) in enumerate(((120, 700), (300, 560), (900, 640), (760, 520), (160, 1000), (950, 1060), (540, 450))):
                eyes(d, x, y, look=1 if x < 540 else -1)
            eyes(d, 470, 1020, 0, 1.2); eyes(d, 610, 1020, 0, 1.2)
        end_card(d, 'PART 3 SOON', pop(t, pp[1]))
        return
    sky(d, NIGHT)
    for cx, wall, roof in ((230, (220, 200, 170), (150, 70, 60)), (850, (200, 220, 200), (80, 110, 90))):
        top = house(d, cx, wall, roof, w=300)
        roof_lights(d, cx, top, t + cx, w=300)
    reindeer(d, 620, 0.7, glow=True, face=-1)
    snowman(d, 420, 1, 0.8, sing=True, t=t)


# --- part 3 ---
def p3s0(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
    for x in (440, 640):
        circ(d, x, 880, 84, fill=(40, 40, 56), outline=None, w=0)
        eyes(d, x, 876, 0, 1.3)
    line(d, [(712, 812), (718, 834)], 8, (120, 170, 255))
    if t >= pp[0]:
        for j, (x, y) in enumerate(((120, 700), (260, 540), (900, 640), (800, 500), (140, 1060), (960, 1080), (540, 440))):
            eyes(d, x, y, look=1 if x < 540 else -1)


def p3s1(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
    if t >= pp[0] - 0.1:
        glow(d, 260, 900, 320, (255, 190, 110))
        a = fig(d, 260, GROUND, s=0.9, shirt=PURPLE, la=-20, ra=120, look=1, face='smile', t=t)
        rrect(d, a['rh'][0] - 10, a['rh'][1] - 70, a['rh'][0] + 10, a['rh'][1], r=4, fill=WHITE, w=5)
        circ(d, a['rh'][0], a['rh'][1] - 84, 12 + 2 * math.sin(t * 12), fill=YEL, outline=None, w=0)
    if t >= pp[1] - 0.1:
        k = fig(d, 820, GROUND, s=0.62, shirt=YEL, la=-20, ra=130, look=-1, face='big', t=t)
        hx, hy = k['rh']
        d.polygon([(P(hx), P(hy)), (P(hx - 400), P(hy - 420)), (P(hx - 140), P(hy - 520))], fill=(80, 80, 60))
        rrect(d, hx - 16, hy - 16, hx + 16, hy + 16, r=4, fill=(70, 70, 80), w=6)
    if t >= g[2]['t0']:
        notes(d, 480, 760, t, 4, YEL)


def p3s2(d, t, g, pp, bob):
    sky(d, (22, 26, 52))
    house(d, 230, (110, 100, 90), (80, 40, 40), lit=False, w=300)
    house(d, 850, (100, 110, 100), (40, 60, 50), lit=False, w=300)
    for j in range(9):
        x = 80 + j * 115
        glow(d, x, BASE + 60, 46, (255, 200, 120))
        circ(d, x, BASE + 60, 9, fill=YEL, outline=None, w=0)
    for j in range(40):
        x, y = (j * 137) % 1080, (j * 251 + t * 90) % 900 + 380
        circ(d, x, y, 5, fill=WHITE, outline=None, w=0)


def p3s3(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(26, 24, 34))
    glow(d, 540, 960, 520, (230, 170, 110))
    shake = min(1, pop(t, pp[1], 0.5))
    a = fig(d, 380, GROUND, shirt=BLUE, la=-20, ra=24 + 66 * shake, look=1, face='smile' if shake else 'flat', t=t)
    b = fig(d, 700, GROUND, shirt=GREEN, la=-24 - 66 * shake, ra=20, look=-1, face='smile', t=t + 1)
    bubble_lines(d, 760, b['top'] - 150, ['Midnight?'], pop(t, pp[0]), 54)
    bubble_lines(d, 330, a['top'] - 150, ['Midnight.'], pop(t, pp[1]), 54)


def p3s4(d, t, g, pp, bob):
    sky(d, DAY, stars=False)
    top = house(d, 850, (200, 220, 200), (80, 110, 90), lit=False, w=300)
    circ(d, 850, top - 60, 50, fill=WHITE, w=8)
    line(d, [(850, top - 60), (850, top - 100)], 7)
    text(d, 850, top + 150, 'OFF AT 12', 34)
    snowman(d, 180, 1, 0.8)
    snowman(d, 360, 1, 0.8)
    sign(d, 270, 640, 'NOON ONLY', 1 if t >= g[1]['t0'] else 0, 36, YEL)
    k = fig(d, 590, GROUND, s=0.62, shirt=YEL, la=-150, ra=150, face='big', t=t)
    sign(d, 590, k['top'] - 70, "IT'S A TIE", pop(t, pp[0]), 40, RED, WHITE)


def p3s5(d, t, g, pp, bob):
    sky(d, NIGHT)
    rrect(d, 120, 560, 960, BASE, r=10, fill=(200, 220, 200), w=12)
    rrect(d, 180, 680, 900, BASE, r=6, fill=(60, 64, 80), w=10)
    for j, x in enumerate((300, 480, 660)):
        snowman(d, x, 1, 0.85, sing=True, t=t + j)
    notes(d, 420, 900, t, 3)
    fig(d, 820, GROUND, s=0.9, shirt=GREEN, la=-110, ra=20, look=-1, face='smile', t=t)
    end_card(d, 'NEW STORY TOMORROW', pop(t, pp[0]))


SCENES = SCENES_BY_PART[PART]
TITLE = f'CHRISTMAS LIGHTS WAR · PART {PART}'


