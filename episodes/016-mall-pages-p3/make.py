"""The Mall That Called My Name, Part 3, the ending (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
p1 = _load('p1', HERE + '/../016-mall-pages-p1/make.py')
p2 = _load('p2', HERE + '/../016-mall-pages-p2/make.py')
guard, speaker, red_cap, counter, clock_led, DARK, LED, kid, BRIGHT = p1.guard, p1.speaker, p1.red_cap, p1.counter, p1.clock_led, p1.DARK, p1.LED, p2.kid, p2.BRIGHT

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.8  # tail: the comment prompt
PART, HOOK, END_CARD, END_Y = 3, ['WHY THE MALL', 'KEPT CALLING ME'], 'EVER HIDE IN A STORE?', 960
SCENES = [
    [('dramatic whisper', 'So a mall that closed two years ago kept paging six-year-old me to the toy store.')],
    [('determined', 'I found the old announcement machine in the basement.')],
    [('gasps', 'Its clock said 1998.')],
    [('amused', 'A storm had knocked out the power,'), ('amused', 'and its backup battery reset it.')],
    [('amused', 'Now it was replaying every page it ever recorded,'), ('amused', 'in order.')],
    [('laughing', 'And the demolition crew had dumped the old lost-and-found on the counters that afternoon.')],
    [('warm', 'So at 3:00 AM, I called my mom.'), ('warm', '"Remember when I got lost at the mall?"')],
    [('laughing', 'She said, "Lost?'), ('laughing', 'You hid in that toy store for two hours.'), ('laughing', 'I recorded that message 40 times."')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
BASEMENT = ((34, 36, 44), (44, 46, 56))
MOM = dict(skin=(240, 200, 170), hair='bun', hair_col=(150, 120, 100), clip=None, shirt=(190, 140, 190), bottom='pants',
           bottom_col=(150, 110, 160), pearls=False, specs=True)  # a one-off: his mom, woken at 3 AM, in her dressing gown

def panels(i, t, T):
    if i in (0, 1, 2, 4): return [(ONE, 'speed', *BASEMENT)]
    if i == 3: return [(TOP, 'speed', (14, 16, 30), (22, 26, 44)), (BOT, 'speed', *BASEMENT)]
    if i == 5: return [(ONE, 'toy_store', (432, 1000))]
    if i == 6: return [(TOP, 'mall_night', (432, 900), DARK), (BOT, 'bedroom', (540, 900), (8, 12, 40, 130))]
    return [(TOP, 'toy_store', (432, 760), BRIGHT), (BOT, 'bedroom', (540, 900), (8, 12, 40, 130))]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][9][0]],
            lambda: [g[0]['words'][4][0]],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][5][0], g[1]['t0']],
            lambda: [g[0]['words'][7][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0']],
            lambda: [g[0]['words'][2][0], g[1]['words'][1][0], g[2]['words'][4][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {0: lambda: [(0.05, 'whirr')], 2: lambda: [(pp[0], 'beep')], 3: lambda: [(pp[0], 'whoosh'), (pp[1], 'beep')],
            4: lambda: [(pp[0], 'whirr')], 6: lambda: [(pp[0], 'beep')]}.get(i, list)()

# ---------- props ----------
def machine(d, x, y, t, s=1.0, clock='06-14-1998', spin=True, blink=False):
    """The mall's old announcement machine: a grey cabinet, two tape reels, a red clock, a grille. (x, y) = top centre."""
    w, h = 400 * s, 620 * s
    rrect(d, x - w, y, x + w, y + h, r=24 * s, fill=(168, 172, 180), w=9 * s)
    ctext(d, x, y + 50 * s, 'PAGING SYSTEM', int(40 * s), INK)
    for k, rx in enumerate((x - 190 * s, x + 190 * s)):  # tape reels
        ry = y + 220 * s
        circ(d, rx, ry, 120 * s, fill=(60, 62, 70), w=8 * s); circ(d, rx, ry, 34 * s, fill=(200, 200, 206), w=6 * s)
        for a in range(3):
            ang = (t * 4 if spin else 0) + a * 2.09 + k
            line(d, [(rx + math.cos(ang) * 40 * s, ry + math.sin(ang) * 40 * s), (rx + math.cos(ang) * 105 * s, ry + math.sin(ang) * 105 * s)], 10 * s, (110, 112, 120))
    line(d, [(x - 190 * s, y + 340 * s), (x + 190 * s, y + 340 * s)], 8 * s, (90, 60, 40))  # the tape between them
    rrect(d, x - 300 * s, y + 380 * s, x + 300 * s, y + 490 * s, r=10 * s, fill=(18, 18, 22), w=7 * s)
    if not blink or (t * 2) % 1 > 0.3: ctext(d, x, y + 435 * s, clock, int(72 * s), LED)
    for k in range(5): line(d, [(x - 300 * s, y + 530 * s + k * 18 * s), (x + 300 * s, y + 530 * s + k * 18 * s)], 6 * s, (110, 114, 124))

def phone(d, x, y, s=1.0):
    rrect(d, x - 26 * s, y - 50 * s, x + 26 * s, y + 50 * s, r=10 * s, fill=(30, 30, 36), w=6 * s)

def lost_box(d, x, y, k=1.0):
    """A LOST & FOUND box on the counter, things spilling out (pop k 0..1)."""
    if k <= 0.05: return
    c.poly(d, [(x - 200, y), (x + 200, y), (x + 180, y - 230), (x - 180, y - 230)], (200, 160, 100), 8)
    ctext(d, x, y - 120, 'LOST & FOUND', int(40 * k), INK)
    line(d, [(x - 330, y - 10), (x - 230, y - 260)], 12, INK); d.pieslice([P(x - 330), P(y - 330), P(x - 130), P(y - 190)], 180, 360, fill=(80, 120, 220), outline=INK, width=P(7))  # umbrella
    rrect(d, x + 220, y - 90, x + 330, y - 10, r=30, fill=(90, 170, 110), w=7)  # a mitten
    circ(d, x + 150, y - 260, 40, fill=(30, 30, 36), w=6); circ(d, x + 240, y - 260, 40, fill=(30, 30, 36), w=6)  # sunglasses
    line(d, [(x + 190, y - 262), (x + 200, y - 262)], 6, INK)

def storm(d, t, on):
    """Top panel: the mall's silhouette under rain, a lightning bolt when the power dies."""
    rrect(d, 120, 640, 960, 960, r=8, fill=(30, 34, 52), w=8)
    ctext(d, 540, 700, 'MALL', 54, (120, 126, 150))
    for j in range(40):
        rx, ry = (j * 97) % 1000 + 40, (j * 211 + t * 900) % 560 + 300
        line(d, [(rx, ry), (rx - 14, ry + 40)], 4, (120, 150, 210))
    if on and int(t * 6) % 3 != 2:
        c.poly(d, [(600, 260), (520, 460), (590, 460), (500, 660), (680, 420), (600, 420), (680, 260)], (255, 240, 120), 6)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off first frame: the old paging machine, reels turning, its red clock stuck on 1998, speaker blaring
        speaker(d, 540, 380, s=1.0, waves=1, t=t, word='HALE...')
        machine(d, 540, 1020, t, s=1.0)
        if t > pp[0]: sign(d, 540, 1780, 'STUCK IN 1998', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 1:
        # down in the basement, his torch finds the machine
        guard(d, 220, 1840, t, s=1.1, face=f, look=1, torch=(-38, 560))  # the beam goes behind the machine, not over its clock
        machine(d, 700, 900, t, s=0.7, spin=True)
        if t > pp[0]: sign(d, 700, 700, 'FOUND IT', min(1, pop(t, pp[0])), 56, YEL, INK)
    elif i == 2:
        # close on the clock: 1998
        clock_led(d, 540, 860, '1998', w=900, h=420, t=t)
        if t > pp[0]: sign(d, 540, 1380, '28 YEARS AGO', min(1, pop(t, pp[0])), 70, RED, WHITE)
    elif i == 3:
        # top: lightning over the mall, the power dies; bottom: the backup battery and the clock rolling back
        storm(d, t, t > pp[0])
        rrect(d, 120, 1200, 420, 1400, r=16, fill=(90, 200, 110), w=8); rrect(d, 420, 1260, 450, 1340, r=4, fill=INK, w=0)
        ctext(d, 270, 1300, 'BACKUP', 40, INK)
        yr = '2026' if t < pp[1] else ('1998' if t > pp[1] + 0.6 else str(int(2026 - 28 * (t - pp[1]) / 0.6)))
        clock_led(d, 760, 1300, yr, w=440, h=220, t=t)
        if t > pp[0]: sign(d, 540, 1600, 'POWER OUT', min(1, pop(t, pp[0])), 60, RED, WHITE)
    elif i == 4:
        # the machine playing back its pages, one after another
        machine(d, 540, 340, t, s=0.75)
        rows = ['PAGE 0411: SILVER SEDAN, LIGHTS ON', 'PAGE 0412: FOOD COURT CLOSING', 'PAGE 0413: HALE, TOY STORE']
        n = 1 + int(max(0, t - pp[0]) / 0.7)
        for j, r in enumerate(rows[:min(n, 3)]):
            rrect(d, 90, 900 + j * 120, 990, 990 + j * 120, r=10, fill=(255, 244, 200) if 'HALE' in r else (220, 224, 232), w=5)
            ctext(d, 120, 945 + j * 120, r, 38, RED if 'HALE' in r else INK, anchor='lm')
        if t > pp[1]: sign(d, 540, 1450, 'IN ORDER', min(1, pop(t, pp[1])), 64, YEL, INK)
    elif i == 5:
        # the toy store counter: the lost-and-found box dumped out, his cap was in it
        counter(d, 1300)
        lost_box(d, 600, 1300, min(1, pop(t, pp[0])))
        red_cap(d, 250, 1290, s=0.8)
        guard(d, 900, 1840, t, s=0.9, face='big', look=-1)
    elif i == 6:
        # top: him in the dark mall, phone to his ear; bottom: Mom, woken at 3 AM, answering
        p = guard(d, 380, 980, t, s=0.9, face=f, look=1, ra=-150)
        phone(d, p['head'][0] + 108, p['head'][1] + 10, 0.9)
        if t > pp[0]: sign(d, 800, 400, '3:00 AM', min(1, pop(t, pp[0])), 56, RED, WHITE)
        m = c.girl(d, 700, 1820, s=0.95, la=-20, ra=-150, look=-1, face='o' if t < pp[1] else 'smile', t=t, **MOM)
        phone(d, m['head'][0] - 108, m['head'][1] + 10, 0.9)
        if t > pp[1]: sign(d, 330, 1300, 'MOM', 1, 50, YEL, INK)
    else:
        # top: 1998, little him hiding behind the counter, grinning; bottom: Mom laughing, "forty times"
        kid(d, 760, 860, t, s=0.75, face='big', la=-20, ra=-20)
        rrect(d, 500, 700, 1000, 990, r=8, fill=(40, 96, 130), w=8)  # the counter, hiding his body
        if t > pp[1]: sign(d, 300, 420, 'HIDING', min(1, pop(t, pp[1])), 56, YEL, INK)
        m = c.girl(d, 540, 1820, s=0.95, la=-20, ra=-150, look=0, face='big', t=t, **MOM)
        phone(d, m['head'][0] + 108, m['head'][1] + 10, 0.9)
        if t > pp[2]: sign(d, 540, 1260, '40 TIMES!', min(1, pop(t, pp[2])), 64, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .9), (2, .9), (3, .9), (4, .95), (5, .9), (6, .9), (7, .7), (7, .99)])
