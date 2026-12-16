"""Draws Part 2's lighthouse backgrounds in Part 1's flat style: assets/bg/lamp_room_night.png (inside the lamp room, the big lens dark)
and lighthouse_gallery.png (outside, the gallery railing under the lantern glass). Navy / teal / cream / red, no outlines, plain bottom third."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
BG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'bg') + '/'

def grad(top, bot, w=W, h=H):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return im

def fog(im, y, h, a=70, seed=0, n=14):
    r = random.Random(seed); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        cx, cy = r.randint(-100, W + 100), y + r.randint(0, h); rw, rh = r.randint(220, 460), r.randint(30, 70)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(190, 205, 215, a))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(28)))

def sky_and_sea(im, horizon):
    d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(60):
        x, y = r.randint(0, W), r.randint(0, horizon - 120); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(210, 216, 228))
    im.paste(grad((34, 56, 76), (22, 36, 54), W, H - horizon), (0, horizon)); d = ImageDraw.Draw(im)
    for k in range(10):
        y = horizon + 30 + k * 34; d.line([(r.randint(0, 300), y), (r.randint(500, 1080), y)], fill=(60, 86, 106), width=3)
    fog(im, horizon - 90, 200, 90, 7)

def lamp_room():
    im = grad((16, 24, 48), (44, 64, 86)).convert('RGBA')
    sky_and_sea(im, 1000)
    d = ImageDraw.Draw(im)
    # iron frame of the glass lantern: a top ring, a sill, vertical mullions (the panes, seen from inside)
    FR = (30, 34, 44)
    d.rectangle([0, 0, W, 120], fill=FR)
    for x in (0, 270, 540, 810, 1080): d.rectangle([x - 14, 120, x + 14, 1230], fill=FR)
    d.rectangle([0, 1230, W, 1300], fill=FR)
    # faint reflections on the glass
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for x in (60, 330, 870): gd.polygon([(x, 160), (x + 40, 160), (x + 140, 1200), (x + 100, 1200)], fill=(220, 230, 240, 22))
    im.alpha_composite(gl); d = ImageDraw.Draw(im)
    # the big lens: a brass-rimmed beehive of glass rings on a pedestal, centre-right, dark (lamp off)
    cx, top, bot, wmax = 720, 430, 1130, 190
    d.rounded_rectangle([cx - wmax * 0.8, top, cx + wmax * 0.8, bot], 40, fill=(40, 50, 64))  # the lens body behind the rings
    for k in range(9):
        y0 = top + (bot - top) * k / 9; y1 = top + (bot - top) * (k + 1) / 9
        wk = wmax * (0.55 + 0.45 * math.sin(math.pi * (k + 0.5) / 9))
        d.rounded_rectangle([cx - wk, y0, cx + wk, y1 - 6], 18, fill=(58, 74, 92) if k % 2 else (72, 90, 108))
        d.line([(cx - wk + 20, y0 + 10), (cx + wk - 20, y0 + 10)], fill=(110, 128, 146), width=3)
    d.rectangle([cx - 200, bot - 4, cx + 200, bot + 22], fill=(150, 112, 58))  # brass rim
    d.rectangle([cx - 200, top - 22, cx + 200, top], fill=(150, 112, 58))
    d.ellipse([cx - 60, 740, cx + 60, 860], fill=(34, 42, 56))  # the dark bulb at the heart
    d.polygon([(cx - 120, bot + 22), (cx + 120, bot + 22), (cx + 90, 1330), (cx - 90, 1330)], fill=(46, 52, 64))  # pedestal
    # plain iron floor, bottom third
    im.paste(grad((62, 66, 78), (40, 44, 56), W, H - 1330), (0, 1330)); d = ImageDraw.Draw(im)
    for y in range(1380, H, 70): d.line([(0, y), (W, y)], fill=(70, 74, 86), width=3)
    im.convert('RGB').save(BG + 'lamp_room_night.png')

def gallery():
    im = grad((14, 22, 46), (40, 62, 84)).convert('RGBA')
    sky_and_sea(im, 1150)
    d = ImageDraw.Draw(im)
    cx = 600
    # the red cap above the lantern
    d.polygon([(cx - 430, 300), (cx + 430, 300), (cx, 40)], fill=(170, 48, 44))
    d.ellipse([cx - 22, 10, cx + 22, 54], fill=(30, 34, 44))
    # lantern glass: dark panes between iron mullions
    d.rectangle([cx - 380, 300, cx + 380, 960], fill=(24, 30, 44))
    for x in range(cx - 380, cx + 381, 190): d.rectangle([x - 12, 300, x + 12, 960], fill=(30, 34, 44))
    d.rectangle([cx - 390, 290, cx + 390, 316], fill=(30, 34, 44)); d.rectangle([cx - 390, 950, cx + 390, 980], fill=(30, 34, 44))
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for x in (cx - 330, cx + 60): gd.polygon([(x, 330), (x + 40, 330), (x + 110, 940), (x + 70, 940)], fill=(220, 230, 240, 26))
    im.alpha_composite(gl); d = ImageDraw.Draw(im)
    # the white tower wall under the lantern, then the gallery deck
    d.rectangle([cx - 400, 980, cx + 400, 1330], fill=(236, 232, 220))
    d.rectangle([cx + 230, 980, cx + 400, 1330], fill=(204, 200, 190))
    # gallery deck and railing in front
    d.rectangle([0, 1320, W, 1352], fill=(30, 34, 44))
    d.line([(0, 1120), (W, 1120)], fill=(30, 34, 44), width=10)
    for x in range(20, W, 80): d.line([(x, 1120), (x, 1320)], fill=(30, 34, 44), width=6)
    # plain stone below, bottom third (the tower falling away into the dark)
    im.paste(grad((56, 62, 74), (34, 38, 50), W, H - 1352), (0, 1352))
    im.convert('RGB').save(BG + 'lighthouse_gallery.png')

lamp_room(); gallery()
