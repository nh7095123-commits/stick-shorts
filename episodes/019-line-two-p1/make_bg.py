"""Draws assets/bg/radio_night.png: the main radio studio at night (story 019), flat vector style, 1080x1920.
Drawn here because Figma's image tool hit its plan limit on 2026-12-13 (layout follows the Figma draft thumbnail).
Points used by make.py: CLOCK centre (250, 470) r 92; DOOR (700, 520)-(965, 1180), its WINDOW (775, 600)-(890, 740);
ONAIR box (760, 395)-(905, 470); desk top 1180, desk front 1225-1560, floor below."""
import os, math
from PIL import Image, ImageDraw, ImageFilter

W, H, S = 1080, 1920, 2
im = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(im)
def R(box, col): d.rectangle([v * S for v in box], fill=col)
def E(box, col): d.ellipse([v * S for v in box], fill=col)
def Pg(pts, col): d.polygon([(x * S, y * S) for x, y in pts], fill=col)

# wall: navy, a little lighter towards the lamp
for y in range(0, 1180, 4):
    u = y / 1180; R((0, y, W, y + 4), (int(26 + 10 * u), int(34 + 12 * u), int(58 + 10 * u)))
# night window on the far left: dark sky, city lights
R((30, 200, 175, 820), (18, 26, 52)); R((40, 210, 165, 810), (24, 40, 78))
for k, (x, y) in enumerate([(60, 520), (90, 600), (130, 560), (70, 690), (120, 720), (150, 650), (100, 470), (55, 760)]):
    R((x, y, x + 14, y + 18), (255, 196, 110) if k % 3 else (120, 180, 220))
R((100, 200, 106, 820), (14, 20, 40))
# acoustic foam: a grid of panels with wedge stripes between window and door
for gx in range(4):
    for gy in range(6):
        x0, y0 = 380 + gx * 78, 300 + gy * 118; x1, y1 = x0 + 70, y0 + 110
        base = (40, 50, 78) if (gx + gy) % 2 else (34, 44, 70)
        R((x0, y0, x1, y1), base)
        for j in range(5):
            if (gx + gy) % 2: R((x0 + j * 14, y0, x0 + j * 14 + 6, y1), (30, 38, 62))
            else: R((x0, y0 + j * 22, x1, y0 + j * 22 + 8), (28, 36, 60))
# a second strip of foam right of the door
for gy in range(6):
    x0, y0 = 990, 300 + gy * 118; R((x0, y0, x0 + 80, y0 + 110), (36, 46, 72))
    for j in range(5): R((x0 + j * 16, y0, x0 + j * 16 + 6, y0 + 110), (28, 36, 60))
# lamp glow on the wall, behind where the lamp stands (left of the desk)
glow = Image.new('L', (W * S, H * S), 0); gd = ImageDraw.Draw(glow)
gd.ellipse([60 * S, 760 * S, 560 * S, 1260 * S], fill=150)
glow = glow.filter(ImageFilter.GaussianBlur(120))
im = Image.composite(Image.new('RGB', im.size, (226, 150, 80)), im, glow); d = ImageDraw.Draw(im)
# clock frame (hands are drawn by make.py so they can show 3:15 or 3:40)
E((250 - 104, 470 - 104, 250 + 104, 470 + 104), (196, 170, 132)); E((250 - 92, 470 - 92, 250 + 92, 470 + 92), (246, 236, 214))
for k in range(12):
    a = math.radians(k * 30); x, y = 250 + 76 * math.sin(a), 470 - 76 * math.cos(a)
    E((x - 6, y - 6, x + 6, y + 6), (70, 60, 56))
# studio door: warm wood, frame, small square window, handle
R((688, 508, 977, 1180), (96, 60, 38)); R((700, 520, 965, 1180), (162, 102, 58))
R((712, 780, 953, 790), (146, 90, 50)); R((712, 960, 953, 970), (146, 90, 50))
R((765, 590, 900, 750), (96, 60, 38)); R((775, 600, 890, 740), (22, 34, 58))
Pg([(775, 600), (820, 600), (775, 660)], (40, 58, 90))
R((925, 860, 950, 876), (220, 200, 160)); E((915, 855, 945, 881), (220, 200, 160))
# red light box above the door (blank: make.py writes ON AIR)
R((752, 387, 913, 478), (60, 20, 24)); R((760, 395, 905, 470), (150, 40, 44))
# desk: top edge, front with panels, kick plate
R((0, 1170, W, 1188), (226, 156, 92)); R((0, 1188, W, 1228), (196, 126, 68))
R((0, 1228, W, 1560), (128, 76, 42))
for x0 in (40, 390, 740):
    R((x0, 1270, x0 + 300, 1510), (116, 68, 38)); R((x0 + 10, 1280, x0 + 290, 1500), (136, 82, 46))
R((0, 1540, W, 1560), (84, 50, 30))
# floor: dark teal carpet
for y in range(1560, H, 4):
    u = (y - 1560) / (H - 1560); R((0, y, W, y + 4), (int(30 - 8 * u), int(52 - 12 * u), int(64 - 12 * u)))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'bg', 'radio_night.png')
im.resize((W, H), Image.LANCZOS).save(out)
print('saved', os.path.abspath(out))
