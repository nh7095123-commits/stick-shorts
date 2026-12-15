"""Draws the lighthouse backgrounds (Figma was over its plan limit on 2026-12-15): assets/bg/lighthouse_night.png, lighthouse_stairs.png.
Flat vector look: soft gradients, navy / teal / cream / warm orange, no outlines, plain bottom third."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
BG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'bg') + '/'

def grad(top, bot, w=W, h=H):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return im

def fog(im, y, h, a=70, seed=0):
    r = random.Random(seed); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(14):
        cx, cy = r.randint(-100, W + 100), y + r.randint(0, h); rw, rh = r.randint(220, 460), r.randint(30, 70)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(190, 205, 215, a))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(28)))

def night():
    im = grad((14, 22, 46), (40, 62, 84)).convert('RGBA'); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for _ in range(90):
        x, y = r.randint(0, W), r.randint(0, 700); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(220, 225, 235))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([110, 170, 330, 390], fill=(240, 236, 210, 60))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(im)
    d.ellipse([170, 230, 270, 330], fill=(240, 236, 214))
    # sea
    sea = grad((34, 56, 76), (22, 36, 54), W, 760); im.paste(sea, (0, 1000))
    d = ImageDraw.Draw(im)
    for k in range(9):
        y = 1040 + k * 26; d.line([(r.randint(0, 300), y), (r.randint(500, 1080), y)], fill=(60, 86, 106), width=3)
    fog(im, 930, 160, 80, 1)
    d = ImageDraw.Draw(im)
    # rock island
    d.polygon([(380, 1500), (480, 1240), (620, 1180), (900, 1170), (1080, 1230), (1080, 1500)], fill=(46, 52, 64))
    d.polygon([(520, 1500), (600, 1300), (760, 1250), (1000, 1290), (1080, 1350), (1080, 1500)], fill=(36, 42, 54))
    # tower: tapered, red and white bands
    cx, top, base, wt, wb = 760, 560, 1230, 62, 104
    for k in range(6):
        y0, y1 = top + (base - top) * k / 6, top + (base - top) * (k + 1) / 6
        a0, a1 = wt + (wb - wt) * k / 6, wt + (wb - wt) * (k + 1) / 6
        d.polygon([(cx - a0, y0), (cx + a0, y0), (cx + a1, y1), (cx - a1, y1)], fill=(236, 232, 220) if k % 2 == 0 else (190, 58, 52))
    shade = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(shade).polygon([(cx + 25, top), (cx + wt, top), (cx + wb, base), (cx + 45, base)], fill=(10, 16, 34, 70))
    im.alpha_composite(shade); d = ImageDraw.Draw(im)
    # gallery, lamp room (dark glass), cap
    d.rectangle([cx - 110, top - 18, cx + 110, top + 4], fill=(30, 34, 44))
    for x in range(cx - 104, cx + 110, 26): d.line([(x, top - 70), (x, top - 18)], fill=(30, 34, 44), width=5)
    d.line([(cx - 110, top - 70), (cx + 110, top - 70)], fill=(30, 34, 44), width=6)
    d.rectangle([cx - 66, top - 160, cx + 66, top - 18], fill=(24, 30, 44))
    for x in (cx - 22, cx + 22): d.line([(x, top - 160), (x, top - 18)], fill=(44, 50, 62), width=6)
    d.polygon([(cx - 84, top - 160), (cx + 84, top - 160), (cx, top - 240)], fill=(170, 48, 44))
    d.ellipse([cx - 12, top - 262, cx + 12, top - 238], fill=(30, 34, 44))
    # cottage with one lit window, left of the tower
    d.rectangle([520, 1120, 660, 1230], fill=(214, 206, 190)); d.polygon([(500, 1125), (590, 1060), (680, 1125)], fill=(70, 60, 64))
    d.rectangle([560, 1150, 600, 1190], fill=(250, 190, 90))
    fog(im, 1180, 60, 50, 2)
    # plain rock floor, bottom third
    d = ImageDraw.Draw(im); im.paste(grad((54, 58, 68), (40, 44, 54), W, 420), (0, 1500))
    d.polygon([(0, 1500), (0, 1380), (260, 1350), (420, 1420), (620, 1500)], fill=(54, 58, 68))
    im.convert('RGB').save(BG + 'lighthouse_night.png')

def stairs():
    im = grad((58, 72, 92), (34, 44, 62)).convert('RGBA'); d = ImageDraw.Draw(im)
    # curved stone wall bands
    for k in range(12):
        y = 120 + k * 95; d.line([(0, y), (W, y + 10)], fill=(66, 80, 100), width=3)
    # porthole with fog
    d.ellipse([140, 330, 420, 610], fill=(30, 36, 48)); d.ellipse([170, 360, 390, 580], fill=(120, 140, 156))
    d.ellipse([200, 420, 360, 520], fill=(150, 166, 178))
    for a in range(0, 360, 45):
        x, y = 280 + 125 * math.cos(math.radians(a)), 470 + 125 * math.sin(math.radians(a)); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(80, 88, 100))
    # iron door, right side, arched, with a line of warm light under it
    x0, x1, y0, y1 = 600, 980, 360, 1300
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle([x0 - 40, y1 - 10, x1 + 60, y1 + 60], fill=(255, 170, 70, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(24))); d = ImageDraw.Draw(im)
    d.rectangle([x0 - 26, y0 + 80, x1 + 26, y1], fill=(90, 96, 108)); d.pieslice([x0 - 26, y0 - 110, x1 + 26, y0 + 270], 180, 360, fill=(90, 96, 108))
    d.rectangle([x0, y0 + 80, x1, y1], fill=(36, 42, 54)); d.pieslice([x0, y0 - 90, x1, y0 + 250], 180, 360, fill=(36, 42, 54))
    for y in (y0 + 260, y0 + 620): d.rectangle([x0, y, x1, y + 22], fill=(26, 30, 40))
    for y in (y0 + 271, y0 + 631):
        for x in range(x0 + 30, x1, 70): d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(70, 76, 88))
    d.ellipse([x0 + 34, y0 + 430, x0 + 74, y0 + 470], fill=(170, 140, 80))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(255, 196, 100))
    # spiral stair rail coming up on the left
    for k in range(9):
        x = 40 + k * 44; y = 1500 - k * 26
        d.line([(x, y), (x, y - 170)], fill=(24, 26, 34), width=8)
    d.line([(20, 1340), (420, 1100)], fill=(24, 26, 34), width=16)
    d.polygon([(0, 1500), (0, 1560), (430, 1330), (430, 1290)], fill=(44, 46, 56))
    # plain stone floor, bottom third
    im.paste(grad((70, 74, 86), (48, 52, 64), W, 600), (0, 1320)); d = ImageDraw.Draw(im)
    fl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(fl).ellipse([x0 - 120, 1290, x1 + 140, 1420], fill=(255, 170, 70, 70))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(30)))
    im.convert('RGB').save(BG + 'lighthouse_stairs.png')

night(); stairs()
