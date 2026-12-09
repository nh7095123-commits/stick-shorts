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
    faces = ['o', 'big', 'smile', 'smug', 'smile', 'big', 'o', 'smile']
    for k, n in enumerate(c.CAST):
        x = 667 + k * 175
        c.cast(d, n, x, 1010 + (k % 2) * 14, s=0.6, face=faces[k], look=1 if x < 1280 else -1, t=1.0 + k)
    title(d, 1280, 588, 92)
    starburst(d, 1720, 520, 0.62, '?!')
    im.reduce(S).save(os.path.join(HERE, 'banner.png'))

def avatar():
    W = 800
    im, d = burst_bg(W, W, 400, 330, col=RED, ray=(236, 92, 82))
    girl(d, 400, 1160, s=2.6, la=-20, ra=20, face='o', look=0, t=1.0)  # her shocked face fills the circle
    starburst(d, 610, 190, 0.75, '?!')
    im.reduce(S).save(os.path.join(HERE, 'avatar.png'))

if __name__ == '__main__':
    banner(); avatar()
