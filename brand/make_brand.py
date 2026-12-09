"""Channel art for Plot Twist Comics: banner.png (2560x1440) and avatar.png (800x800), in the comic style of the episodes."""
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import comic as c
from comic import P, S, girl, guy, starburst, rrect, ctext, circ, INK, RED, YEL, WHITE

BLUE_BG, DOT = (52, 120, 220), (36, 92, 186)

def burst_bg(w, h, cx, cy, col=BLUE_BG, ray=(70, 140, 235)):
    """Comic 'pow' background: rays from a point, then a halftone dot screen."""
    im = Image.new('RGB', (w * S, h * S), col); d = ImageDraw.Draw(im)
    for j in range(0, 360, 12):
        a0, a1 = math.radians(j), math.radians(j + 6); R = (w + h) * S
        d.polygon([(cx * S, cy * S), (cx * S + R * math.cos(a0), cy * S + R * math.sin(a0)), (cx * S + R * math.cos(a1), cy * S + R * math.sin(a1))], fill=ray)
    step = 22 * S
    for y in range(0, im.height, step):
        for x in range((y // step % 2) * step // 2, im.width, step):
            r = step * 0.16; d.ellipse([x - r, y - r, x + r, y + r], fill=DOT)
    return im, d

def title(d, x, y, size):
    """PLOT TWIST in white comic letters on red, COMICS on a yellow caption box under it."""
    w1 = c.ctw('PLOT TWIST', size) / 2 + 50
    rrect(d, x - w1, y - size * 0.75, x + w1, y + size * 0.75, r=18, fill=RED, w=12)
    ctext(d, x, y, 'PLOT TWIST', size, WHITE, stroke=5, sc=INK)
    s2 = size * 0.62; w2 = c.ctw('COMICS', s2) / 2 + 44
    rrect(d, x - w2, y + size * 0.78, x + w2, y + size * 0.78 + s2 * 1.35, r=6, fill=c.CAPTION_BG, w=10)
    ctext(d, x, y + size * 0.78 + s2 * 0.68, 'COMICS', s2, INK)

def banner():
    W, H = 2560, 1440
    im, d = burst_bg(W, H, 1280, 720)
    # the title sits in YouTube's 1546x423 safe area; the whole cast lines up under it (heads stay in the safe area on phones)
    poses = {  # everyone in their own pose (arms stay clear of heads so every pose reads)
        'mia':    dict(la=-25, ra=105, face='o', lean=-6),               # startled, one hand flung out
        'zoe':    dict(la=-100, ra=100, ll=-18, rl=18, face='big'),       # arms wide, ta-da
        'priya':  dict(la=-20, ra=92, face='smug', lean=8),              # pointing: "I knew it"
        'rose':   dict(la=-15, ra=125, face='smile', lean=-4),           # a little wave
        'hale':   dict(la=-20, ra=138, face='smile'),                    # rubbing the back of his head
        'marcus': dict(la=-125, ra=40, ll=-14, rl=10, face='big'),       # pointing up, mid-laugh
        'dave':   dict(la=-70, ra=70, face='o', lean=10),                # arms out, shocked
        'walt':   dict(la=-25, ra=32, ll=-4, rl=4, face='smug', lean=-10),  # leaning on his cane, amused
    }
    for k, n in enumerate(c.CAST):
        x = 667 + k * 175
        p = c.cast(d, n, x, 1010 + (k % 2) * 14, s=0.6, look=1 if x < 1280 else -1, t=1.0 + k, **poses[n])
        if n == 'walt': c.line(d, [p['rh'], (p['rh'][0] + 6, 1010 + (k % 2) * 14)], 9, (120, 80, 50))  # cane
    title(d, 1280, 588, 92)
    starburst(d, 1720, 520, 0.62, '?!')
    im.reduce(S).save(os.path.join(HERE, 'banner.png'))

def avatar():
    """Two of the cast, shocked by a twist, under a big '?!': reads at thumbnail size, no small text."""
    W = 800
    im, d = burst_bg(W, W, 400, 360, col=RED, ray=(236, 92, 82))
    c.cast(d, 'hale', 540, 1170, s=2.05, la=-20, ra=20, face='o', look=-1, t=1.0)
    c.cast(d, 'mia', 270, 1150, s=2.05, la=-20, ra=20, face='o', look=1, t=1.0)
    starburst(d, 405, 150, 1.05, '?!')
    im.reduce(S).save(os.path.join(HERE, 'avatar.png'))

if __name__ == '__main__':
    banner(); avatar()
