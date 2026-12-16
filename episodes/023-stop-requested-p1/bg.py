"""Draws two story-023 backgrounds (Figma hit its Starter-plan call limit on 2026-12-16 after the bus aisle):
assets/bg/bus_cab_night.png (the driver's cab: windshield onto a wet night road, dashboard) and
assets/bg/bus_shelter_night.png (a lonely glass bus shelter in the rain). Flat vector look, navy / teal / cream / warm orange,
no outlines, plain bottom third. bus_aisle_night.png came from Figma (gpt-image-2.5-sunburst)."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
BG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'bg') + '/'

def grad(top, bot, w=W, h=H):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return im

def glow(im, x, y, r, col, a=90, blur=40):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))

def rain(im, seed, y0=0, y1=H, n=260, a=70):
    r = random.Random(seed); g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for _ in range(n):
        x, y = r.randint(-100, W), r.randint(y0, y1); L = r.randint(30, 70)
        d.line([(x, y), (x + L * 0.25, y + L)], fill=(200, 215, 230, a), width=2)
    im.alpha_composite(g)

def cab():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    # windshield view: sky, city glow, road in perspective (vanishing point 540, 560)
    view = grad((12, 20, 42), (34, 52, 76), W, 820).convert('RGBA'); im.alpha_composite(view, (0, 170))
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for k in range(9):  # far buildings
        x = k * 130 - 20 + r.randint(-20, 20); h = r.randint(90, 240)
        d.rectangle([x, 560 - h, x + 100, 560], fill=(26, 38, 60))
        for wy in range(560 - h + 20, 550, 36):
            for wx in range(x + 14, x + 90, 30):
                if r.random() < 0.3: d.rectangle([wx, wy, wx + 12, wy + 14], fill=(240, 190, 100))
    d.polygon([(0, 990), (500, 560), (580, 560), (1080, 990)], fill=(36, 40, 52))  # road
    for k in range(7):  # centre dashes
        t0, t1 = (k / 7) ** 2, ((k + 0.45) / 7) ** 2
        y0, y1 = 560 + 430 * t0, 560 + 430 * t1; w0, w1 = 2 + 16 * t0, 2 + 16 * t1
        d.polygon([(540 - w0, y0), (540 + w0, y0), (540 + w1, y1), (540 - w1, y1)], fill=(230, 200, 110))
    for side in (-1, 1):  # street lamps both sides
        for k in range(5):
            t = ((k + 1) / 5.5) ** 1.6
            x = 540 + side * (60 + 520 * t); y = 560 + 300 * t; h = 30 + 380 * t
            d.line([(x, y), (x, y - h)], fill=(30, 34, 46), width=int(3 + 9 * t))
            d.line([(x, y - h), (x - side * 40 * t, y - h)], fill=(30, 34, 46), width=int(3 + 7 * t))
            glow(im, int(x - side * 40 * t), int(y - h + 8), int(20 + 60 * t), (255, 170, 70), 120, 18)
            d = ImageDraw.Draw(im)
            d.ellipse([x - side * 40 * t - 6 - 8 * t, y - h, x - side * 40 * t + 6 + 8 * t, y - h + 10 + 8 * t], fill=(255, 214, 140))
            g = Image.new('RGBA', im.size, (0, 0, 0, 0))  # wet reflection on the road
            ImageDraw.Draw(g).rectangle([x - side * 40 * t - 6 - 10 * t, y + 10, x - side * 40 * t + 6 + 10 * t, min(990, y + 160 * t + 40)], fill=(255, 170, 70, 60))
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    rain(im, 2, 170, 990, 140, 50)
    d = ImageDraw.Draw(im)
    # cab frame: roof band (sign goes here in the scene), pillars, wipers
    d.rectangle([0, 0, W, 170], fill=(206, 200, 184)); d.rectangle([0, 150, W, 176], fill=(40, 70, 80))
    d.polygon([(0, 170), (70, 170), (40, 1000), (0, 1000)], fill=(40, 60, 72))
    d.polygon([(W, 170), (W - 70, 170), (W - 40, 1000), (W, 1000)], fill=(40, 60, 72))
    d.line([(300, 985), (520, 760)], fill=(20, 22, 28), width=10); d.line([(780, 985), (1000, 760)], fill=(20, 22, 28), width=10)
    # dashboard
    dash = grad((44, 92, 100), (26, 54, 64), W, 300).convert('RGBA'); im.alpha_composite(dash, (0, 990)); d = ImageDraw.Draw(im)
    d.rectangle([0, 990, W, 1004], fill=(70, 120, 124))
    for x in (230, 380):  # two dim gauges, left side (the camera monitor is drawn on the right in the scene)
        d.ellipse([x - 62, 1070, x + 62, 1194], fill=(18, 30, 40)); d.ellipse([x - 50, 1082, x + 50, 1182], fill=(30, 60, 70))
        d.line([(x, 1132), (x + 34, 1100)], fill=(250, 160, 60), width=6)
    for k in range(6): d.rounded_rectangle([110 + k * 60, 1220, 150 + k * 60, 1250], 6, fill=(90, 140, 140) if k % 2 else (230, 150, 60))
    # plain floor, bottom third
    im.paste(grad((32, 40, 56), (22, 28, 42), W, 630), (0, 1290))
    d = ImageDraw.Draw(im); d.rectangle([0, 1290, W, 1302], fill=(18, 22, 32))
    im.convert('RGB').save(BG + 'bus_cab_night.png')

def shelter():
    im = grad((14, 22, 44), (44, 60, 82)).convert('RGBA'); d = ImageDraw.Draw(im)
    r = random.Random(7)
    for k in range(12):  # dark tree line
        x = k * 100 - 30 + r.randint(-20, 20); rr = r.randint(90, 150)
        d.ellipse([x - rr, 820 - rr * 1.4, x + rr, 860], fill=(18, 34, 44))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle([0, 700, W, 900], fill=(160, 180, 196, 60))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    # road (back) and pavement
    d.rectangle([0, 1120, W, 1300], fill=(40, 46, 58)); d.rectangle([0, 1100, W, 1124], fill=(120, 124, 130))
    for x in range(20, W, 200): d.rectangle([x, 1200, x + 110, 1214], fill=(200, 190, 140))
    d.rectangle([0, 980, W, 1100], fill=(66, 72, 84))
    # street lamp, right
    d.line([(880, 1100), (880, 420)], fill=(28, 32, 44), width=16); d.line([(880, 420), (800, 420)], fill=(28, 32, 44), width=12)
    glow(im, 800, 450, 200, (255, 170, 70), 90, 50); glow(im, 800, 1060, 260, (255, 170, 70), 50, 60)
    d = ImageDraw.Draw(im); d.ellipse([772, 424, 828, 448], fill=(255, 216, 150))
    # glass shelter, left of centre
    x0, x1, top, bot = 150, 690, 640, 1080
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.rectangle([x0, top, x1, bot], fill=(170, 210, 220, 46)); gd.rectangle([x0 + 20, top + 30, x1 - 20, top + 200], fill=(250, 210, 140, 40))
    im.alpha_composite(gl); d = ImageDraw.Draw(im)
    d.rectangle([x0 - 20, top - 40, x1 + 20, top], fill=(36, 70, 80))
    for x in (x0, (x0 + x1) // 2, x1): d.rectangle([x - 8, top, x + 8, bot], fill=(36, 70, 80))
    d.rectangle([x0 + 40, top + 4, x1 - 40, top + 16], fill=(255, 220, 150))
    glow(im, (x0 + x1) // 2, top + 80, 220, (255, 210, 140), 50, 40); d = ImageDraw.Draw(im)
    d.rectangle([x0 + 80, 950, x1 - 80, 975], fill=(150, 110, 70)); d.rectangle([x0 + 100, 975, x0 + 114, 1060], fill=(60, 60, 70)); d.rectangle([x1 - 114, 975, x1 - 100, 1060], fill=(60, 60, 70))
    # sign pole and blank green plate (the name is drawn in the scene)
    d.line([(800, 1100), (800, 760)], fill=(80, 86, 96), width=12)
    d.rounded_rectangle([700, 760, 900, 880], 10, fill=(40, 120, 80))
    rain(im, 9, 0, 1300, 320, 80)
    # wet plain floor, bottom third
    d = ImageDraw.Draw(im); im.paste(grad((52, 58, 72), (34, 40, 52), W, 620), (0, 1300))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle([760, 1300, 840, 1700], fill=(255, 170, 70, 50))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
    im.convert('RGB').save(BG + 'bus_shelter_night.png')

if __name__ == '__main__':
    cab(); shelter()
