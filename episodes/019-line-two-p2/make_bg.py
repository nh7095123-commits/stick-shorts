"""Draws two backgrounds for story 019, flat vector style like radio_night (make_bg.py in Part 1), 1080x1920:
assets/bg/radio_hall.png: the station hallway at night. Studio A door (left) DOOR_A (110, 560)-(420, 1300), its light box (150, 470)-(380, 535);
  Studio B door (right) DOOR_B (640, 560)-(950, 1300), its name plate (680, 470)-(910, 535); end window (455, 300)-(605, 700); floor from 1300.
assets/bg/studio_b.png: Studio B, locked since 1987: dust, faded foam, a boarded window with light slits, an old desk (top 1160),
  a reel-to-reel on the left of the desk (90-380), an empty space on the right of the desk for the phone and notebook (make.py draws them)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

W, H, S = 1080, 1920, 2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'bg')

def canvas():
    im = Image.new('RGB', (W * S, H * S)); return im, ImageDraw.Draw(im)
def tools(d):
    R = lambda box, col: d.rectangle([v * S for v in box], fill=col)
    E = lambda box, col: d.ellipse([v * S for v in box], fill=col)
    Pg = lambda pts, col: d.polygon([(x * S, y * S) for x, y in pts], fill=col)
    return R, E, Pg

# ---------- the hallway ----------
im, d = canvas(); R, E, Pg = tools(d)
for y in range(0, 1300, 4):
    u = y / 1300; R((0, y, W, y + 4), (int(34 + 12 * u), int(44 + 12 * u), int(70 + 8 * u)))
for x0 in (120, 760):  # ceiling light strips
    R((x0, 90, x0 + 200, 112), (230, 236, 220)); R((x0 - 10, 112, x0 + 210, 120), (60, 70, 96))
glow = Image.new('L', im.size, 0); gd = ImageDraw.Draw(glow)
for x0 in (120, 760): gd.ellipse([(x0 - 120) * S, 40 * S, (x0 + 320) * S, 520 * S], fill=90)
glow = glow.filter(ImageFilter.GaussianBlur(90))
im = Image.composite(Image.new('RGB', im.size, (150, 160, 170)), im, glow); d = ImageDraw.Draw(im); R, E, Pg = tools(d)
# end-of-hall window: night sky, a few city lights
R((445, 290, 615, 710), (96, 100, 110)); R((455, 300, 605, 700), (20, 30, 62))
for x, y in [(480, 560), (520, 610), (570, 580), (500, 660), (560, 650), (590, 620)]: R((x, y, x + 12, y + 16), (255, 196, 110))
R((527, 300, 533, 700), (96, 100, 110))
# chair rail and baseboard
R((0, 1000, W, 1012), (58, 70, 100)); R((0, 1270, W, 1300), (40, 34, 40))
# Studio A door: warm wood, window, handle; light box above (make.py writes ON AIR)
R((98, 548, 432, 1300), (96, 60, 38)); R((110, 560, 420, 1300), (162, 102, 58))
R((122, 820, 408, 830), (146, 90, 50)); R((122, 1020, 408, 1030), (146, 90, 50))
R((200, 620, 330, 770), (96, 60, 38)); R((210, 630, 320, 760), (22, 34, 58)); Pg([(210, 630), (250, 630), (210, 685)], (40, 58, 90))
E((375, 905, 405, 935), (220, 200, 160))
R((142, 462, 388, 543), (60, 20, 24)); R((150, 470, 380, 535), (150, 40, 44))
# Studio B door: older, greyer wood, scuffs, its window boarded; plate above (make.py writes STUDIO B)
R((628, 548, 962, 1300), (80, 66, 56)); R((640, 560, 950, 1300), (122, 100, 82))
for y0 in (690, 900, 1110): R((652, y0, 938, y0 + 8), (104, 86, 70))
R((730, 620, 860, 770), (80, 66, 56)); R((740, 630, 850, 760), (40, 36, 40))
for k in range(3): Pg([(735, 650 + k * 40), (855, 630 + k * 40), (855, 652 + k * 40), (735, 672 + k * 40)], (150, 118, 82))
E((905, 905, 935, 935), (170, 160, 140))
R((672, 462, 918, 543), (70, 64, 60)); R((680, 470, 910, 535), (196, 186, 160))
random.seed(19)
for _ in range(14):  # scuffs on the old door
    x, y = random.randint(660, 930), random.randint(800, 1280); R((x, y, x + random.randint(10, 40), y + 4), (100, 82, 66))
# floor: grey-blue linoleum tiles
for y in range(1300, H, 4):
    u = (y - 1300) / (H - 1300); R((0, y, W, y + 4), (int(70 - 18 * u), int(80 - 18 * u), int(96 - 18 * u)))
for k in range(-6, 14):
    x0 = 540 + k * 140; Pg([(x0, 1300), (x0 + 4, 1300), (540 + (x0 - 540) * 2.6 + 6, H), (540 + (x0 - 540) * 2.6, H)], (58, 66, 82))
for y in (1380, 1500, 1660, 1860): R((0, y, W, y + 4), (58, 66, 82))
im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'radio_hall.png'))

# ---------- Studio B ----------
im, d = canvas(); R, E, Pg = tools(d)
for y in range(0, 1160, 4):
    u = y / 1160; R((0, y, W, y + 4), (int(78 + 14 * u), int(70 + 10 * u), int(66 + 6 * u)))
for gx in range(5):  # faded foam, some panels missing
    for gy in range(4):
        if (gx, gy) in ((1, 2), (3, 0), (4, 3)): continue
        x0, y0 = 560 + gx * 98, 260 + gy * 140
        if x0 + 90 > W - 10: continue
        R((x0, y0, x0 + 90, y0 + 130), (96, 86, 80))
        for j in range(5): R((x0 + j * 18, y0, x0 + j * 18 + 7, y0 + 130), (86, 76, 72))
# boarded window on the left, morning light through the slits
R((70, 260, 430, 760), (60, 52, 50)); R((84, 274, 416, 746), (250, 196, 130))
for k in range(5): Pg([(70, 300 + k * 92), (430, 276 + k * 92), (430, 350 + k * 92), (70, 374 + k * 92)], (128, 96, 66))
beam = Image.new('L', im.size, 0); bd = ImageDraw.Draw(beam)
bd.polygon([(84 * S, 280 * S), (416 * S, 280 * S), (700 * S, 1900 * S), (150 * S, 1900 * S)], fill=60)
beam = beam.filter(ImageFilter.GaussianBlur(50))
im = Image.composite(Image.new('RGB', im.size, (250, 210, 150)), im, beam); d = ImageDraw.Draw(im); R, E, Pg = tools(d)
# old calendar on the wall: 1987 (make.py does not need to draw it)
R((470, 300, 540, 400), (220, 210, 180)); R((470, 300, 540, 322), (170, 60, 50))
for j in range(4): R((478, 334 + j * 16, 532, 340 + j * 16), (150, 140, 120))
# cobwebs in both top corners
for cx, sx in ((0, 1), (W, -1)):
    for r in (60, 110, 160):
        d.arc([(cx - r) * S, (-r) * S, (cx + r) * S, r * S], 0, 180, fill=(200, 196, 190), width=3 * S)
    for a in (10, 35, 60, 85):
        ar = math.radians(a); d.line([(cx * S, 0), ((cx + sx * 180 * math.cos(ar)) * S, (180 * math.sin(ar)) * S)], fill=(200, 196, 190), width=3 * S)
# the old desk
R((0, 1150, W, 1170), (170, 140, 104)); R((0, 1170, W, 1210), (146, 116, 84)); R((0, 1210, W, 1560), (106, 82, 60))
for x0 in (40, 390, 740): R((x0, 1250, x0 + 300, 1510), (96, 74, 54)); R((x0 + 10, 1260, x0 + 290, 1500), (114, 88, 64))
# reel-to-reel on the left of the desk
R((90, 900, 380, 1152), (70, 66, 64)); R((100, 910, 370, 1142), (110, 104, 98))
for cx in (170, 300):
    E((cx - 58, 950, cx + 58, 1066), (50, 46, 46)); E((cx - 46, 962, cx + 46, 1054), (150, 140, 128)); E((cx - 12, 996, cx + 12, 1020), (50, 46, 46))
R((140, 1090, 330, 1110), (50, 46, 46))
for j in range(4): E((150 + j * 50, 1118, 170 + j * 50, 1138), (200, 190, 170))
# a dust sheet over a chair, right, behind the desk
Pg([(820, 1150), (860, 920), (930, 880), (1010, 930), (1040, 1150)], (196, 190, 178))
# floor: dusty boards
for y in range(1560, H, 4):
    u = (y - 1560) / (H - 1560); R((0, y, W, y + 4), (int(110 - 20 * u), int(96 - 18 * u), int(82 - 16 * u)))
for x in range(0, W, 120): R((x, 1560, x + 4, H), (88, 76, 64))
# dust: specks everywhere
for _ in range(500):
    x, y = random.randint(0, W), random.randint(0, H); r = random.choice((2, 2, 3, 4))
    E((x - r, y - r, x + r, y + r), (200, 188, 168))
im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'studio_b.png'))
print('saved radio_hall.png and studio_b.png')
