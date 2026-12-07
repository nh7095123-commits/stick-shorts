"""Channel art for Petty Tales: banner.png (2560x1440) and avatar.png (800x800). Reuses the episode drawing code."""
import math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'episodes', '001-label-maker'))
import make as m  # noqa: E402
from make import P, S, fig, label, text, tw, rrect, circ, cat, label_maker, INK, WHITE, RED, BLUE, ORANGE, YEL  # noqa: E402

PEACH, PEACH2 = (253, 214, 170), (255, 226, 190)


def sunburst(d, w, h, cx, cy):
    d.rectangle([0, 0, P(w), P(h)], fill=PEACH)
    for n in range(0, 24, 2):
        a0, a1 = math.radians(n * 15), math.radians(n * 15 + 15)
        d.polygon([(P(cx), P(cy))] + [(P(cx + 4000 * math.cos(a)), P(cy + 4000 * math.sin(a))) for a in (a0, a1)], fill=PEACH2)


def banner():
    W, H = 2560, 1440  # YouTube: everything important inside the centre 1546x423 (x 507-2053, y 508-931)
    im = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(im)
    sunburst(d, W, H, W / 2, H / 2)
    m.SH[0] = (226, 182, 136)
    # cast at the sides of the safe area
    a = fig(d, 585, 915, s=0.82, shirt=BLUE, la=-128, ra=24, look=-1, face='smile', t=1)
    label(d, a['lh'][0] - 30, a['lh'][1] - 6, 1, 30)
    cat(d, 722, 918, 0.4, tag=1.1)
    b = fig(d, 1945, 915, s=0.82, shirt=ORANGE, la=-24, ra=128, look=-1, face='smug', t=1)
    label_maker(d, b['rh'][0] + 30, b['rh'][1] - 8)
    # name and tagline in the middle
    text(d, W / 2, 640, 'PETTY TALES', 150)
    w = tw('NEW STORY EVERY DAY  ·  3 PARTS', 44) / 2 + 40
    rrect(d, W / 2 - w, 760, W / 2 + w, 840, r=40, fill=RED, outline=None, w=0)
    text(d, W / 2, 800, 'NEW STORY EVERY DAY  ·  3 PARTS', 44, WHITE)
    return im.reduce(S)


def avatar():
    N = 800
    im = Image.new('RGB', (N * S, N * S))
    d = ImageDraw.Draw(im)
    sunburst(d, N, N, N / 2, N * 0.42)
    m.SH[0] = (226, 182, 136)
    f = fig(d, N / 2, N * 1.32, s=1.95, shirt=ORANGE, la=-20, ra=20, face='smug', look=0, t=1)
    hx, hy = f['head']
    label(d, hx, hy + 128, 1, 64, 'PETTY')
    return im.reduce(S)


if __name__ == '__main__':
    banner().save(os.path.join(HERE, 'banner.png'))
    avatar().save(os.path.join(HERE, 'avatar.png'))
    # self-check: YouTube's sizes
    assert Image.open(os.path.join(HERE, 'banner.png')).size == (2560, 1440)
    assert Image.open(os.path.join(HERE, 'avatar.png')).size == (800, 800)
    print('ok')
