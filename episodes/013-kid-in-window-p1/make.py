"""The Kid in the Window, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1050}  # scene 0: caption in the lower panel so the hook card and caption both leave the boy's window clear
PART, HOOK, END_CARD, END_Y = 1, ['HE WAVES', 'EVERY NIGHT AT 11'], 'FOLLOW FOR PART 2', 1010
SCENES = [
    [('curious', 'Every night at exactly 11, a little boy waves at me from the house across the street.')],
    [('warm', 'So I wave back.'), ('warm', 'Every night, for three weeks.')],
    [('curious', "He's always in the same window, upstairs, with a little lamp on.")],
    [('curious', 'Yesterday, I asked my neighbor, Mrs. Kemp, about his family.')],
    [('creeped out', 'She stared at me.'), ('dramatic whisper', '"Nobody has lived in that house for twenty years."')],
    [('scared', 'That night, at 11, his lamp came on again.'), ('gasps', 'And this time, he waved me over.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT, DUSK = (8, 12, 40, 60), (60, 30, 70, 70)
GLASS = (395, 420, 481, 575)  # the boy's window (upstairs left of old_house_night), background coordinates
WIN = (437, 470)  # focus that puts his window in the upper half of a panel
LAMP = (255, 170, 70)
KEMP = dict(skin=(236, 200, 170), hair='curly', hair_col=(205, 205, 210), clip=None, shirt=(70, 130, 90), bottom_col=(96, 84, 74), pearls=False)

def panels(i, t, T):
    if i == 0: return [(TOP, 'old_house_night', (437, 590), None, 1.7), (BOT, 'mia_room_night', (360, 760), NIGHT)]
    if i == 1: return [(ONE, 'mia_room_night', (420, 960), NIGHT)]
    if i == 2: return [(ONE, 'old_house_night', (437, 470), None, 3.2)]
    if i in (3, 4): return [(ONE, 'street', (540, 1100), DUSK)]
    return [(TOP, 'old_house_night', WIN, None, 1.7), (BOT, 'mia_room_night', (360, 760), NIGHT)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][7][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][6][0], g[0]['words'][10][0]],
            lambda: [g[0]['words'][5][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][7][0]],
            lambda: [g[0]['words'][5][0], g[1]['words'][4][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {4: lambda: [(pp[1], 'whoosh')], 5: lambda: [(pp[0], 'creak'), (pp[1], 'whoosh')]}.get(i, list)()

# ---------- props (parts 2 and 3 import these) ----------
def boy(d, x, y, s, t, wave=None, face='smile', look=0):
    """The boy: small, short dark hair, red tee. wave: 'wave' (hand up, side to side) | 'beckon' (hand curling toward him) | 'point' | None."""
    ra = 18
    if wave == 'wave': ra = 128 + 22 * math.sin(t * 9)
    if wave == 'beckon': ra = 95 + 45 * max(0, math.sin(t * 6))
    if wave == 'point': ra = 70  # arm straight out (Part 3)
    return c.guy(d, x, y, s=s, hair='buzz', hair_col=(40, 30, 26), top='tee', shirt=(206, 52, 52), pants=(50, 60, 90),
                 face=face, look=look, t=t, ra=ra, la=-12)

def window(d, M, t, lit=True, wave='wave', face='smile', alpha=255):
    """His upstairs window through panel map M: warm lamp glow, the little lamp, the boy from the chest up, clipped to the glass."""
    x0, y0 = M(GLASS[0], GLASS[1]); x1, y1 = M(GLASS[2], GLASS[3])
    w = x1 - x0
    lay = Image.new('RGBA', d._image.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    if lit:
        ld.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(236, 150, 70, alpha))
        for k in range(6):  # soft glow around the lamp, bottom right (opaque rings: alpha rings would punch holes in the layer)
            r = w * (0.6 - k * 0.08); u = k / 5
            col = tuple(int(a + (b - a) * u) for a, b in zip((240, 160, 78), (255, 214, 140))) + (alpha,)
            ld.ellipse([P(max(x0, x1 - w * 0.2 - r)), P(y1 - w * 0.25 - r), P(x1 - w * 0.2 + r), P(y1 - w * 0.25 + r)], fill=col)
        boy(ld, x0 + w * 0.4, y0 + w * 2.25, w / 300, t, wave=wave, face=face)
        lx, ly = x1 - w * 0.2, y1 - w * 0.12  # the little lamp: shade and base
        c.poly(ld, [(lx - w * 0.12, ly - w * 0.22), (lx + w * 0.12, ly - w * 0.22), (lx + w * 0.17, ly - w * 0.08), (lx - w * 0.17, ly - w * 0.08)], (255, 236, 180), max(2, w * 0.02))
        line(ld, [(lx, ly - w * 0.08), (lx, ly)], max(3, w * 0.04))
    else:
        ld.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(18, 22, 34, 255))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).rectangle([P(x0), P(y0), P(x1), P(y1)], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), mask, mask))
    d._image.alpha_composite(lay)
    return (x0, y0, x1, y1)

def mailbox(d, x, y, s=1.0):
    line(d, [(x, y), (x, y - 190 * s)], 18 * s, (90, 70, 50))
    rrect(d, x - 60 * s, y - 270 * s, x + 60 * s, y - 190 * s, r=30 * s, fill=(70, 90, 120), w=7 * s)
    c.poly(d, [(x + 40 * s, y - 262 * s), (x + 48 * s, y - 262 * s), (x + 48 * s, y - 300 * s), (x + 80 * s, y - 300 * s), (x + 80 * s, y - 280 * s), (x + 40 * s, y - 280 * s)], RED, 4 * s)

def clock(d, x, y, k=1, txt='11:00 PM'):
    if k <= 0.05: return
    rrect(d, x - 130 * k, y - 46 * k, x + 130 * k, y + 46 * k, r=12 * k, fill=(20, 20, 26), w=6 * k)
    ctext(d, x, y, txt, 54 * k, (255, 70, 60))

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: a lit window across the street, a little boy waving; below, Mia at her window waving back
        window(d, c.MAP[0], t + 0.5)  # +0.5: nobody blinks on frame one
        clock(d, 860, 560)
        p = c.cast(d, 'mia', 380, 1800, s=0.95, look=-1, face=f, t=t + 0.5, pj=True, la=-98 - 14 * math.sin(t * 8), ra=12)
    elif i == 1:
        # she waves back from her bedroom window, night after night
        k = math.sin(t * 8)
        c.cast(d, 'mia', 470, 1760, s=1.25, look=-1, face=f, t=t, pj=True, la=-98 - 14 * k, ra=15)
        if t > pp[0]: starburst(d, 790, 620, min(1, pop(t, pp[0])) * 0.8, 'HI!')
        if t > pp[1]: sign(d, 760, 1060, '21 NIGHTS', min(1, pop(t, pp[1])), 60, YEL, INK)
    elif i == 2:
        # close on his window: same window, upstairs, the little lamp
        box = window(d, c.MAP[0], t)
        if t > pp[0]: sign(d, 540, box[3] + 90, 'SAME WINDOW', min(1, pop(t, pp[0])), 56, RED, WHITE)
        if t > pp[1]:
            k = min(1, pop(t, pp[1]))
            sign(d, 540, box[3] + 230, 'LITTLE LAMP', k, 52, YEL, INK)
    elif i == 3:
        # dusk at the mailbox: Mia asks old Mrs. Kemp about the boy's family
        mailbox(d, 860, 1780, 1.1)
        c.cast(d, 'mia', 330, 1780, s=1.15, look=1, face=f, t=t, la=-20, ra=60)
        c.girl(d, 700, 1780, s=1.1, look=-1, face='smile' if t < pp[0] else 'o', t=t, la=-30, ra=20, **KEMP)
        if t > pp[0]: sign(d, 540, 640, 'HIS FAMILY?', min(1, pop(t, pp[0])), 58, YEL, INK)
    elif i == 4:
        # she stares; then whispers that nobody has lived there for twenty years
        c.cast(d, 'mia', 300, 1780, s=1.05, look=1, face=f, t=t, la=-10, ra=10)
        c.girl(d, 690, 1800, s=1.3, look=-1, face='flat' if t < g[1]['t0'] else 'worried', t=t, la=-10, ra=10, **KEMP)
        if t > pp[0]: starburst(d, 760, 640, min(1, pop(t, pp[0])) * 0.75, 'STARE')
        if t > pp[1]: sign(d, 540, 900, 'EMPTY FOR 20 YEARS', min(1, pop(t, pp[1])), 60, RED, WHITE)
    else:
        # 11 PM again: his window is dark, then the lamp comes on; he isn't waving now, he beckons; Mia freezes
        lit = t > pp[0]
        window(d, c.MAP[0], t, lit=lit, wave='beckon' if t > g[1]['t0'] else 'wave', face='smile')
        clock(d, 860, 560, 1)
        if lit: starburst(d, 250, 420, min(1, pop(t, pp[0])) * 0.7, 'CLICK')
        c.cast(d, 'mia', 380, 1800, s=0.95, look=-1, face=f, t=t, pj=True, la=-30, ra=-40 if t > pp[1] else 10)
        if t > pp[1]: sign(d, 790, 1400, 'COME OVER', min(1, pop(t, pp[1])), 52, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .6), (1, .9), (2, .9), (3, .9), (4, .9), (5, .2), (5, .7), (5, .99)])
