# Build to Survive #1 — zombie mall. Runs in the Higgsfield sandbox (images live there).
import json, subprocess, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
PY, PH = 560, 760
F = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
font = lambda s: ImageFont.truetype(F, s)
YEL, RED = (255, 214, 0), (230, 40, 40)
FIX = {'Kitty': 'Kiddie', 'Marques': 'Marcus', 'wire': 'wires', 'weld': 'welds'}
words = [[FIX.get(w, w), a, b] for w, a, b in json.load(open('words.json'))]
END = 62.96
# (start, image, day badge, [(t, label, x, y)])  x,y = 0..1 in the image
SC = [
    (0.0, 0, 'THE OUTBREAK', []),
    (8.4, 1, 'DAY 1', [(10.0, 'VENDING MACHINE WALL', .50, .30)]),
    (15.0, 2, 'DAY 5', [(17.3, 'KIDDIE POOL FARM', .45, .70), (19.7, 'RAIN CATCHERS', .13, .40)]),
    (23.2, 3, 'DAY 12', [(25.2, 'SOLAR + CAR BATTERIES', .16, .38), (29.7, 'CART WALL', .80, .38)]),
    (31.8, 4, 'DAY 30', [(34.2, 'ROPE LADDER', .86, .60), (36.2, 'FOOD COURT KITCHEN', .17, .48), (38.4, 'ROPE BRIDGE', .55, .28)]),
    (41.4, 5, 'DAY 60', [(42.5, 'SPIKED CART WALL', .22, .66), (44.1, 'LOOKOUT', .47, .10), (45.7, 'ROOF GARDEN', .80, .30), (46.5, 'SOLAR', .27, .36)]),
    (49.4, 6, 'DAY 100', []),
]
imgs = {i: Image.open(f's{i}.png').convert('RGB') for i in range(7)}
backs = {}
for i, im in imgs.items():
    b = im.resize((int(H * im.width / im.height), H))
    x0 = (b.width - W) // 2
    b = b.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28))
    backs[i] = Image.blend(b, Image.new('RGB', (W, H), (10, 10, 20)), .45)

def stroke_text(d, xy, s, f, fill, sw=8, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill='black', anchor=anchor)

def ease(u): return 1 - (1 - min(max(u, 0), 1)) ** 3

def panel(i, t, t0, t1):
    im = imgs[i]; u = (t - t0) / (t1 - t0)
    z = 1.0 + .10 * u
    ch = im.height / z; cw = ch * W / PH
    cw = min(cw, im.width)
    dx = (im.width - cw) * (.35 + .3 * u if i % 2 else .65 - .3 * u)
    cy = (im.height - ch) / 2
    box = (dx, cy, dx + cw, cy + ch)
    return im.resize((W, PH), Image.LANCZOS, box=box), box

def label(fr, d, s, x, y, box, k):
    im_w, im_h = 1344, 752
    px = (x * im_w - box[0]) / (box[2] - box[0]) * W
    py = PY + (y * im_h - box[1]) / (box[3] - box[1]) * PH
    f = font(int(34 * (0.6 + 0.4 * k)))
    tw = d.textlength(s, font=f)
    px = min(max(px, tw / 2 + 30), W - tw / 2 - 30)
    py = min(max(py, PY + 40), PY + PH - 40)
    d.rounded_rectangle((px - tw / 2 - 18, py - 30, px + tw / 2 + 18, py + 30), 14, fill='white', outline='black', width=5)
    d.text((px, py), s, font=f, fill='black', anchor='mm')

def caption(d, t):
    cur = [w for w in words if w[1] <= t + .05]
    if not cur: return
    i = len(cur) - 1
    # 3-word chunks
    c0 = (i // 3) * 3; chunk = words[c0:c0 + 3]
    if t > chunk[-1][2] + .6: return
    big = max(chunk, key=lambda w: len(re.sub(r'\W', '', w[0])))
    f = font(84); y = 1440
    s = [re.sub(r'[,]', '', w[0]).upper() for w in chunk]
    total = sum(d.textlength(x, font=f) for x in s) + 24 * (len(s) - 1)
    if total > 1000:
        f = font(int(84 * 1000 / total)); total = sum(d.textlength(x, font=f) for x in s) + 24 * (len(s) - 1)
    x = W / 2 - total / 2
    for w, txt in zip(chunk, s):
        col = YEL if w is big else 'white'
        stroke_text(d, (x, y), txt, f, col, 9, 'lm'); x += d.textlength(txt, font=f) + 24

def frame(t):
    k = max(j for j, s in enumerate(SC) if s[0] <= t)
    t0, i, day, labs = SC[k]; t1 = SC[k + 1][0] if k + 1 < len(SC) else END
    fr = backs[i].copy(); d = ImageDraw.Draw(fr)
    p, box = panel(i, t, t0, t1)
    if k and t - t0 < .25:  # crossfade from the previous scene
        pp, _ = panel(SC[k - 1][1], t, SC[k - 1][0], t0)
        p = Image.blend(pp, p, (t - t0) / .25)
    fr.paste(p, (0, PY)); d.rectangle((0, PY - 6, W, PY), fill='black'); d.rectangle((0, PY + PH, W, PY + PH + 6), fill='black')
    for lt, s, x, y in labs:
        if t >= lt: label(fr, d, s, x, y, box, ease((t - lt) / .25))
    stroke_text(d, (W / 2, 210), 'BUILD TO SURVIVE', font(64), 'white', 8)
    stroke_text(d, (W / 2, 290), 'ZOMBIE MALL', font(46), YEL, 7)
    kk = ease((t - t0) / .3)
    f = font(int(96 * (.5 + .5 * kk))); tw = d.textlength(day, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 34, 360, W / 2 + tw / 2 + 34, 480), 22, fill=RED, outline='black', width=7)
    d.text((W / 2, 420), day, font=f, fill='white', anchor='mm')
    if t >= 56.3:  # the leaflet
        k2 = ease((t - 56.3) / .35)
        lw, lh = int(684 * k2) or 1, int(468 * k2) or 1
        sheet = Image.new('RGBA', (760, 520), (250, 246, 232, 255)); sd = ImageDraw.Draw(sheet)
        sd.rectangle((0, 0, 759, 519), outline='black', width=8)
        sd.text((380, 110), 'ATTENTION SURVIVORS', font=font(52), fill=RED, anchor='mm')
        sd.text((380, 240), 'THE OUTBREAK', font=font(70), fill='black', anchor='mm')
        sd.text((380, 330), 'IS OVER', font=font(70), fill='black', anchor='mm')
        sd.text((380, 440), 'SINCE: DAY 40', font=font(48), fill=(60, 60, 60), anchor='mm')
        sheet = sheet.resize((lw, lh)).rotate(-4, expand=True, resample=Image.BICUBIC)
        fr.paste(sheet, (int(W / 2 - sheet.width / 2), int(1590 - sheet.height / 2)), sheet)
    if 56.3 <= t < 59.5: pass
    elif t >= 59.5:
        k3 = ease((t - 59.5) / .3)
        stroke_text(d, (W / 2, 1450), 'WOULD YOU HAVE', font(int(80 * k3) or 1), 'white', 9)
        stroke_text(d, (W / 2, 1550), 'LEFT SOONER?', font(int(92 * k3) or 1), YEL, 10)
        if t >= 61.6: stroke_text(d, (W / 2, 1700), 'FOLLOW FOR THE NEXT BUILD', font(54), 'white', 7)
    else:
        caption(d, t)
    return fr

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:  # still frames for QA
        for s in sys.argv[1:]:
            frame(float(s)).resize((540, 960)).save(f'q_{s}.jpg', quality=80)
        sys.exit()
    n = int(END * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'vo.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', 'tmp_mall.mp4'], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    import os; os.replace('tmp_mall.mp4', 'Build to Survive - Zombie Mall.mp4'); print('done')
