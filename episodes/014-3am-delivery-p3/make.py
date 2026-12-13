"""The 3 AM Delivery, Part 3 (comic style). Usage: make.py preview | render [--force]
Reuses Part 1's helpers (package, key, note, led, hale, hale_close, clipped, glow, feed) and Part 2's (unit_door, present, key_ring).
New here: the old woman (girl() with a white bun, round glasses, green cardigan, grey skirt and a long red knitted scarf), the doorbell
camera's view cone, an old photo, the Sunday dinner table."""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, '..', folder, 'make.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
p1, p2 = _load('p1', '014-3am-delivery-p1'), _load('p2', '014-3am-delivery-p2')
package, key, note, led, hale, hale_close, clipped, glow, feed, STEP, NIGHT = (getattr(p1, n) for n in
    ('package', 'key', 'note', 'led', 'hale', 'hale_close', 'clipped', 'glow', 'feed', 'STEP', 'NIGHT'))
unit_door, present, key_ring, HALL, DOOR4B = p2.unit_door, p2.present, p2.key_ring, p2.HALL, p2.DOOR

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.6  # tail: the comment prompt card
PART, HOOK, END_CARD, END_Y = 3, ['WHO KEEPS', 'LEAVING THESE?'], 'WOULD YOU HAVE TOLD HER?', 1560
END_SIZE = 52
SCENES = [
    [('dramatic whisper', 'So someone kept leaving keys at my door at 3:07 AM, and one opened a room full of presents with my name on them.')],
    [('determined', 'Last night, I waited behind the door.')],
    [('nervous', '3:07. Knock, knock.')],
    [('gasps', 'It was a tiny old woman in a knitted scarf.')],
    [('gasps', 'Too short for my doorbell camera.')],
    [('warm', 'She used to live in my apartment.')],
    [('warm', 'Her grandson, also named Hale, moved away years ago and stopped visiting.')],
    [('warm', "She'd been sending every key on her old ring, one a night.")],
    [('warm', '"It\'s time," she said.')],
    [('dramatic whisper', "I didn't have the heart to tell her.")],
    [('warm', 'So now, every Sunday, I have dinner with my new grandma.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
SCARF, SCARF_D = (214, 46, 50), (160, 28, 36)
GRAN = dict(hair='bun', hair_col=(238, 238, 242), specs=True, clip=None, shirt=(70, 132, 86), bottom_col=(128, 128, 138), pearls=False)
SEPIA = (120, 80, 30, 110)
CAM = (215, 610)  # the doorbell camera on the brick wall, left of the door (background coordinates)

# ---------- props new in part 3 ----------
def scarf(d, neck, s, t, tail=1.0):
    """The long red knitted scarf: a wrap round the neck, one end hanging down past the knees, swinging a little."""
    nx, ny = neck
    sw = math.sin(t * 3.2) * 8 * s
    rrect(d, nx - 46 * s, ny - 6 * s, nx + 46 * s, ny + 24 * s, r=12 * s, fill=SCARF, w=6 * s)
    L = 200 * s * tail
    pts = [(nx + 14 * s, ny + 12 * s), (nx + 44 * s, ny + 12 * s), (nx + 48 * s + sw, ny + L), (nx + 16 * s + sw, ny + L)]
    c.poly(d, pts, SCARF, 6 * s)
    for j in range(1, int(L / (34 * s))):  # knitted stripes
        yy = ny + 12 * s + j * 34 * s; u = (yy - ny) / max(L, 1)
        line(d, [(nx + 15 * s + sw * u, yy), (nx + 46 * s + sw * u, yy)], 4 * s, SCARF_D)
    for j in range(4):  # fringe
        fx = nx + 18 * s + sw + j * 9 * s
        line(d, [(fx, ny + L), (fx, ny + L + 18 * s)], 4 * s, SCARF)

def gran(d, x, y, s, t, f='smile', **kw):
    """The old woman: small (about 0.75 of Hale), white bun, round glasses, green cardigan, grey skirt, the red scarf over her top."""
    r = c.girl(d, x, y, s=s, t=t, face=f, **{**GRAN, **kw})
    hx, hy = r['head']
    scarf(d, (hx + kw.get('lean', 0) * 0, hy + 84 * s * 0.8 + 4 * s), s, t)
    return r

def gran_close(d, box, x, head_y, s, t, f, **kw):
    return clipped(d, box, lambda ld: gran(ld, x, head_y + 335 * s, s, t, f, **kw))

def cone(d, x, y, x0, x1, yb, k=1.0):
    """The doorbell camera's view: a pale blue wedge from the lens down to the step. Drawn before the characters, so it sits behind them."""
    if k <= 0.02: return
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, 'RGBA')
    ld.polygon([(P(x), P(y)), (P(x0), P(yb)), (P(x1), P(yb))], fill=(150, 210, 255, int(70 * k)))
    d._image.alpha_composite(lay)
    line(d, [(x, y), (x0, yb)], 4, (180, 225, 255)); line(d, [(x, y), (x1, yb)], 4, (180, 225, 255))

def doorbell(d, x, y, s=1.0):
    rrect(d, x - 30 * s, y - 52 * s, x + 30 * s, y + 52 * s, r=12 * s, fill=(40, 42, 50), w=6 * s)
    circ(d, x, y - 18 * s, 16 * s, fill=(20, 24, 40), outline=(120, 130, 150), w=4 * s)
    circ(d, x, y + 26 * s, 10 * s, fill=(120, 200, 255), w=3 * s)

def inner_door(d, x0, y0, x1, y1, shake=0.0):
    """His front door seen from inside the flat: dark panel, handle, peephole."""
    rrect(d, x0 - 18 + shake, y0 - 18, x1 + 18 + shake, y1, r=4, fill=(90, 70, 56), w=8)
    rrect(d, x0 + shake, y0, x1 + shake, y1, r=2, fill=(56, 62, 78), w=8)
    rrect(d, x0 + 40 + shake, y0 + 60, x1 - 40 + shake, y0 + (y1 - y0) * 0.45, r=4, fill=None, outline=(36, 40, 54), w=6)
    circ(d, (x0 + x1) / 2 + shake, y0 + 150, 12, fill=(210, 210, 220), w=4)  # peephole
    circ(d, x0 + 50 + shake, (y0 + y1) / 2 + 40, 16, fill=(214, 190, 120), w=5)  # handle

def photo(d, x, y, w, h, k, fn, caption=None, tilt=0):
    """A white-bordered photo with something drawn in it (fn(ld, box)); pops by k."""
    if k <= 0.05: return
    w, h = w * k, h * k
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=6, fill=(250, 246, 232), w=7)
    box = (x - w / 2 + 22, y - h / 2 + 22, x + w / 2 - 22, y + h / 2 - (70 if caption else 22) * k)
    rrect(d, *box, r=2, fill=(206, 182, 140), w=4)
    clipped(d, box, lambda ld: fn(ld, box))
    if caption: ctext(d, x, y + h / 2 - 38 * k, caption, 40 * k, (60, 50, 40))

def table(d, x, y, w):
    """The dinner table in front of them (hides their legs): cream cloth, two plates, a pie, a candle."""
    rrect(d, x - w / 2, y, x + w / 2, y + 300, r=10, fill=(246, 238, 220), w=8)
    for j in range(7): line(d, [(x - w / 2 + 40 + j * (w - 80) / 6, y + 40), (x - w / 2 + 40 + j * (w - 80) / 6, y + 290)], 4, (226, 214, 190))
    rrect(d, x - w / 2 - 10, y - 16, x + w / 2 + 10, y + 26, r=10, fill=(238, 226, 200), w=7)
    for px in (x - w * 0.3, x + w * 0.3):
        d.ellipse([P(px - 80), P(y - 22), P(px + 80), P(y + 14)], fill=WHITE, outline=INK, width=P(5))
        d.ellipse([P(px - 40), P(y - 14), P(px + 40), P(y + 4)], fill=(230, 160, 90), outline=None)
    d.ellipse([P(x - 70), P(y - 46), P(x + 70), P(y + 6)], fill=(214, 150, 70), outline=INK, width=P(6))  # pie
    for j in range(-2, 3): line(d, [(x + j * 22 - 10, y - 34), (x + j * 22 + 10, y - 10)], 4, (170, 100, 40))
    rrect(d, x + 110, y - 120, x + 128, y - 14, r=3, fill=(250, 246, 236), w=4)  # candle
    c.poly(d, [(x + 119, y - 160), (x + 108, y - 128), (x + 130, y - 128)], (255, 190, 60), 3)

# ---------- this part ----------
def panels(i, t, T):
    if i == 0: return [(TOP, 'his_door_night', (420, 1050), None, 1.05), (BOT, HALL, (548, 1000), None, 1.12)]
    if i == 1: return [(ONE, 'bedroom', (430, 1000), NIGHT, 1.05)]
    if i == 2: return [(TOP, 'bedroom', (430, 900), NIGHT, 1.05), (BOT, 'speed', (40, 34, 60), (58, 50, 84))]
    if i in (3, 4): return [(ONE, 'his_door_night', (500, 1050), None, 1.05)]
    if i == 5: return [(TOP, 'his_door_night', (540, 900), SEPIA, 1.05), (BOT, 'speed', (70, 52, 40), (92, 70, 54))]
    if i == 6: return [(TOP, 'speed', (52, 70, 60), (66, 88, 76)), (BOT, 'his_door_night', (420, 1100), None, 1.15)]
    if i == 7: return [(ONE, 'his_door_night', (420, 1100), None, 1.05)]
    if i == 8: return [(TOP, 'speed', (70, 30, 36), (96, 42, 48)), (BOT, HALL, (548, 1000), None, 1.12)]
    if i == 9: return [(ONE, 'speed', (40, 34, 60), (58, 50, 84))]
    return [(ONE, 'bedroom', (300, 1000), (60, 30, 0, 30), 1.1)]

def pops(i, T):
    g = T['segs']; W_ = lambda n: g[0]['words'][n][0]
    return [lambda: [W_(4), W_(9), W_(14), W_(18)],          # keys, 3:07, room, presents
            lambda: [W_(3), W_(5)],                          # waited, behind
            lambda: [W_(0), W_(1), W_(2)],                   # 3:07, knock, knock
            lambda: [W_(3), W_(4), W_(8)],                   # tiny, old, scarf
            lambda: [W_(1), W_(4)],                          # short, doorbell
            lambda: [W_(2), W_(5)],                          # used, apartment
            lambda: [W_(1), W_(4), W_(5), W_(10)],           # grandson, Hale, moved, stopped
            lambda: [W_(3) + 0.38 * j for j in range(7)] + [W_(9)],  # every key, one by one; one a night
            lambda: [W_(0), W_(2)],                          # it's time, she said
            lambda: [W_(1), W_(4)],                          # didn't, heart
            lambda: [W_(2), W_(3), W_(6), W_(9)]][i]()       # every, Sunday, dinner, grandma

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'step'), (pp[2], 'step')], 3: lambda: [(0.05, 'creak')], 10: lambda: [(0.05, 'whoosh')]}.get(i, list)()

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: the doorbell feed at 3:07, the step empty but for the package... and the end of a red scarf at the bottom edge
        sx, sy = c.MAP[0](*STEP)
        package(d, sx + 40, sy - 20, 1.0)
        sw = math.sin(t * 4) * 14  # the end of a red knitted scarf, swinging into the bottom of the frame
        def tail(ld):
            c.poly(ld, [(sx + 250 + sw, 1000), (sx + 262 + sw * 1.4, 800), (sx + 330 + sw * 1.4, 806), (sx + 322 + sw, 1000)], SCARF, 7)
            for j in range(5): line(ld, [(sx + 258 + sw * 1.3, 830 + j * 34), (sx + 326 + sw * 1.2, 834 + j * 34)], 5, SCARF_D)
            for j in range(5): line(ld, [(sx + 268 + j * 13 + sw * 1.4, 800), (sx + 266 + j * 13 + sw * 1.6, 778)], 5, SCARF)
        clipped(d, TOP, tail)
        feed(d, TOP, t, (3, 7, 2))
        if t < 0.4 or t > pp[1]: led(d, 820, 880, '3:07 AM', min(1, pop(t, -0.3 if t < 0.4 else pp[1])))
        starburst(d, 870, 640, min(1, pop(t, -0.2)) * 0.6, '???')
        for j in range(3): key(d, sx - 60 + j * 60, sy - 210, 0.5, ang=-70 + j * 20, k=min(1, pop(t, pp[0] + 0.06 * j)))
        x, yb = 540, 1560  # unit 4B, sized to fit the lower panel
        clipped(d, BOT, lambda ld: unit_door(ld, x, yb, 260, 440, ajar=0.6, t=t, light=0.7))
        if t > pp[3]: sign(d, 760, 1240, 'ALL FOR "HALE"', min(1, pop(t, pp[3])), 50, YEL, INK)
    elif i == 1:
        # inside his flat, lights off: he crouches beside the front door, ear to it, waiting
        inner_door(d, 600, 640, 960, 1700)
        led(d, 280, 520, '3:06 AM')
        hale(d, 470, 1720, 1.15, t, f, look=1, la=-140, ra=-40, lean=10, ll=-20, rl=20)
        if t > pp[0]: sign(d, 300, 760, 'WAITING...', min(1, pop(t, pp[0])), 50, YEL, INK)
    elif i == 2:
        # 3:07 on the clock, the door jumps: KNOCK KNOCK; below, Hale frozen
        sh = 6 * math.sin(t * 60) if (pp[1] < t < pp[1] + 0.3 or pp[2] < t < pp[2] + 0.3) else 0
        inner_door(d, 560, 200, 900, 1000, shake=sh)
        led(d, 290, 440, '3:07 AM' if t > pp[0] else '3:06 AM', 1 + 0.1 * max(0, 1 - abs(t - pp[0]) * 5))
        for j in (1, 2):
            if t > pp[j]: starburst(d, 330 + (j - 1) * 120, 640 + (j - 1) * 150, min(1, pop(t, pp[j])) * 0.75, 'KNOCK!')
        hale_close(d, BOT, 540, 1380, 2.0, t, f, look=1, la=-10, ra=10)
    elif i == 3:
        # the door's open: on the step, a tiny old woman in a long red scarf, holding the package up; Hale towers over her
        sx, sy = c.MAP[0](*STEP)
        r = gran(d, sx + 60, sy + 120, 0.95 * min(1, 0.6 + pop(t, pp[0], 0.4) * 0.4), t, 'smile', la=-55, ra=55)
        package(d, (r['lh'][0] + r['rh'][0]) / 2 - 10, max(r['lh'][1], r['rh'][1]) + 30, 0.42, label='HALE')
        hale(d, 800, 1800, 1.3, t, f, look=-1, la=-30, ra=-150)
        if t > pp[0]: sign(d, 300, 520, 'TINY!', min(1, pop(t, pp[0])), 60, YEL, INK)
        if t > pp[2]: starburst(d, 560, 1000, min(1, pop(t, pp[2])) * 0.6, 'SCARF!')
    elif i == 4:
        # why the camera never caught her: its view cone passes right over her bun
        cx, cy = c.MAP[0](*CAM)
        k = min(1, pop(t, pp[1] - 0.2))
        if k > 0.02:  # the camera sees a wedge at grown-up height; she stands below it
            lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, 'RGBA')
            ld.polygon([(P(cx), P(cy)), (P(1054), P(cy + 0.12 * (1054 - cx))), (P(1054), P(cy + 0.72 * (1054 - cx)))], fill=(150, 210, 255, int(70 * k)))
            d._image.alpha_composite(lay)
            line(d, [(cx, cy), (1054, cy + 0.72 * (1054 - cx))], 4, (180, 225, 255))
        doorbell(d, cx, cy, 1.0)
        sx, sy = c.MAP[0](*STEP)
        gx = 620
        gran(d, gx, sy + 330, 0.95, t, 'smile', la=-20, ra=20)
        hale(d, 920, 1800, 1.1, t, f, look=-1, la=-20, ra=-40)
        if t > pp[0]:
            k = min(1, pop(t, pp[0]))
            line(d, [(gx - 120, 1220), (gx - 120, sy + 330)], 6 * k, YEL); line(d, [(gx - 140, 1220), (gx - 100, 1220)], 6 * k, YEL)
            sign(d, 560, 470, 'UNDER THE CAMERA', k, 50, RED, WHITE)
    elif i == 5:
        # an old photo (sepia): her, years ago, at this same door; below, her and Hale at the door now
        sx, sy = c.MAP[0](*STEP)
        gran(d, sx + 140, sy + 70, 1.0, t, 'smile', la=-20, ra=-150, hair_col=(150, 100, 60))
        if t > pp[1]: sign(d, 700, 480, 'HER OLD PLACE', min(1, pop(t, pp[1])), 52, YEL, INK)
        rrect(d, 60, 860, 300, 940, r=8, fill=(250, 240, 210), w=5); ctext(d, 180, 900, '1979', 48, (90, 60, 30))
        gran(d, 320, 1760, 0.9, t, 'smile', la=-30, ra=-120)
        hale(d, 740, 1800, 1.15, t, f, look=-1, la=-30, ra=20)
    elif i == 6:
        # the grandson: a photo of a young man, tagged HALE; MOVED AWAY. Below, she shows it to Hale
        def boy(ld, box):
            x0, y0, x1, y1 = box
            c.guy(ld, (x0 + x1) / 2, y1 + 120, s=1.0, t=t, face='smile', hair='buzz', hair_col=(60, 40, 30), shirt=(210, 140, 40), top='hoodie', la=-10, ra=10)
        photo(d, 300, 620, 400, 520, min(1, pop(t, pp[0])), boy, caption='HALE', tilt=0)
        if t > pp[1]: sign(d, 790, 560, 'ALSO HALE', min(1, pop(t, pp[1])), 52, YEL, INK)
        if t > pp[2]: sign(d, 790, 720, 'MOVED AWAY', min(1, pop(t, pp[2])), 50, RED, WHITE)
        if t > pp[3]: sign(d, 790, 880, 'NO VISITS', min(1, pop(t, pp[3])), 50, RED, WHITE)
        gran(d, 330, 1760, 0.9, t, 'worried' if t > pp[3] else 'smile', la=-140, ra=-30)
        hale(d, 760, 1800, 1.15, t, f, look=-1, la=-20, ra=20)
    elif i == 7:
        # her old key ring: one key leaves it each night; the ring empties as she sets one more package on his step
        kx = 760
        n = 7 - sum(1 for p in pp[:7] if t > p)
        circ(d, kx, 520, 100, fill=None, outline=(70, 70, 80), w=16)
        for j in range(n):
            a = 90 + (j - 3) * 22
            key(d, kx + 100 * math.cos(math.radians(a)), 520 + 100 * math.sin(math.radians(a)) + 40, 0.8, ang=a)
        for j in range(7):  # the keys that left, flying down to the step
            if t > pp[j]:
                u = min(1, (t - pp[j]) / 0.5)
                key(d, kx + (360 - kx) * u, 640 + (1180 - 640) * u, 0.6, ang=200 * u, k=1 - u * 0.999 if u >= 1 else 1)
        sx, sy = c.MAP[0](*STEP)
        package(d, sx + 30, sy - 10, 1.0, open_=True)
        gran(d, sx + 260, sy + 330, 0.95, t, 'smile', la=-120, ra=-20)
        if t > pp[7]: sign(d, 760, 900, 'ONE A NIGHT', min(1, pop(t, pp[7])), 54, YEL, INK)
    elif i == 8:
        # "It's time": her close up holding the note; below, unit 4B waiting, the presents for Hale
        gran_close(d, TOP, 330, 520, 1.8, t, 'smile', la=-10, ra=-150)
        if t > pp[0]: note(d, 760, 520, k=min(1, pop(t, pp[0], 0.4)), tilt=3 * math.sin(t * 9))
        x, yb = 540, 1560  # unit 4B, sized to fit the lower panel
        clipped(d, BOT, lambda ld: unit_door(ld, x, yb, 260, 440, ajar=0.6, t=t, light=0.8))
        if t > pp[1]: sign(d, 760, 1720 - 120, 'HIS PRESENTS', min(1, pop(t, pp[1])), 48, YEL, INK)
    elif i == 9:
        # Hale, holding a present tagged HALE, can't tell her; she beams beside him
        r = hale(d, 700, 1760, 1.35, t, f, look=-1, la=-35, ra=35)
        present(d, (r['lh'][0] + r['rh'][0]) / 2, max(r['lh'][1], r['rh'][1]) + 70, 240, 150, 0, tag=True)
        gran(d, 300, 1780, 1.0, t, 'big', la=-150, ra=-20)
        if t > pp[0]: starburst(d, 330, 560, min(1, pop(t, pp[0])) * 0.7, 'SHHH...')
        if t > pp[1]:
            k = min(1, pop(t, pp[1]))
            for sx in (-1, 1): circ(d, 760 + sx * 26 * k, 560, 30 * k, fill=RED, w=5)
            c.poly(d, [(760 - 54 * k, 570), (760 + 54 * k, 570), (760, 640 * k + 570 * (1 - k))], RED, 5)
    else:
        # Sunday dinner: both at his table, a pie between them, the red scarf on her chair; SUNDAY
        gran(d, 330, 1500, 1.0, t, 'big', la=-30, ra=-140)
        c.cast(d, 'hale', 760, 1520, s=1.2, t=t, face=f, look=-1, la=-140, ra=-20)
        table(d, 540, 1300, 920)
        if t > pp[1]: sign(d, 540, 470, 'EVERY SUNDAY', min(1, pop(t, pp[1])), 62, YEL, INK)
        if t > pp[3]: starburst(d, 540, 720, min(1, pop(t, pp[3])) * 0.7, 'GRANDMA!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .8), (1, .8), (2, .9), (3, .9), (4, .9), (5, .9), (6, .9), (7, .9), (8, .9), (9, .9), (10, .7), (10, .99)])
