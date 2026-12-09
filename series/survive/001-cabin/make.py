"""COULD YOU SURVIVE? #1 Snowed in (demo). The long-form, teach-something format: a wide illustrated panel on a blurred
backdrop, 2-3 word captions with one highlighted word, a day badge, supplies and tip cards, our cast as "you".
Usage: make.py preview | render"""
import sys, os, math, json, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'engine'))
import comic as c
from comic import P, S, pop, cast, starburst, circ, line, rrect, INK, WHITE, RED, YEL

W, H, FPS = 1080, 1920, 30
WIDE = os.path.join(ROOT, 'assets', 'wide')
VOICE = HERE + '/voice/full.wav'
WORDS = json.load(open(HERE + '/voice/words.json'))
END = WORDS[-1][2] / 1000 + 2.2
PY0, PH = 640, 608  # the wide panel: full width, 16:9, centred a little above the middle
CAP_Y = 548
HI = (96, 150, 255)  # highlighted caption word
CREAM = (246, 241, 230)
YOU = 'priya'  # "you" is played by Priya this time (her ponytail keeps raised arms in view)
SRC = 'Tips: CDC · Ready.gov'

def t_of(i): return WORDS[i][1] / 1000
def find(word, after=0):
    return next(k for k in range(after, len(WORDS)) if WORDS[k][0].strip('.,?!').lower() == word)

# scenes: (start time, kind, data). kind 'pic' = wide picture with the cast; 'card' = cream info card.
SC = [
    (0.0, 'pic', 'blizzard'),
    (t_of(find('you', 18)), 'card', 'supplies'),
    (t_of(find('your', 30)), 'pic', 'oven'),
    (t_of(find("don't")), 'card', 'tip_co'),
    (t_of(find('instead')), 'pic', 'one_room'),
    (t_of(find('day', 80)) - 0.2, 'pic', 'snow'),
    (t_of(find('stop')) - 0.1, 'card', 'tip_snow'),
    (t_of(find('day', 100)) - 0.2, 'pic', 'cold'),
    (t_of(find('if')) - 0.1, 'card', 'tip_core'),
    (t_of(find('then', 140)) - 0.2, 'pic', 'plow'),
    (t_of(find("there's", 160)) - 0.2, 'pic', 'lodge'),
    (t_of(find('would')) - 0.2, 'card', 'end'),
]
DAYS = [(0.0, 1), (t_of(find('day', 80)), 2), (t_of(find('day', 100)), 3), (t_of(find('day', 145)), 4)]
IMG = {'blizzard': 'cabin_blizzard', 'oven': 'cabin_inside', 'one_room': 'cabin_inside', 'snow': 'cabin_blizzard',
       'cold': 'cabin_inside', 'plow': 'plow_lodge', 'lodge': 'plow_lodge'}
TINT = {'cold': (10, 20, 60, 120), 'snow': (255, 255, 255, 40)}
FOCUS = {'lodge': ((768, 432), (1180, 300), 1.0, 1.9)}  # pan from the whole view to the lodge, zooming in

_cache = {}
def wide(name, tint=None):
    k = (name, tint)
    if k not in _cache:
        im = Image.open(f'{WIDE}/{name}.png').convert('RGB')
        if tint: im = Image.alpha_composite(im.convert('RGBA'), Image.new('RGBA', im.size, tint)).convert('RGB')
        bd = im.resize((int(H * im.width / im.height), H)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(28))
        bd = ImageEnhance.Brightness(bd).enhance(0.55)
        _cache[k] = (im, bd)
    return _cache[k]

def scene_at(t):
    k = max(j for j, s in enumerate(SC) if s[0] <= t)
    return k, SC[k][0], (SC[k + 1][0] if k + 1 < len(SC) else END)

def chunks():
    """Caption groups of up to 3 words, broken after punctuation; each with the word to highlight."""
    out, cur = [], []
    for k, w in enumerate(WORDS):
        cur.append(k)
        if len(cur) == 3 or w[0][-1] in '.,?!:' or (k + 1 < len(WORDS) and WORDS[k + 1][1] - w[2] > 350):
            out.append(cur); cur = []
    if cur: out.append(cur)
    KEY = {'blizzard', 'power', 'road', 'degrees', 'food', 'water', 'fireplace', 'gas', 'oven', "don't", 'carbon', 'monoxide',
           'see', 'smell', 'kills', 'hundreds', 'room', 'doors', 'layers', 'thirsty', 'snow', 'handful', 'stop', 'cools', 'inside',
           'melt', 'boil', 'fire', 'dying', 'numb', 'cold', 'center', 'chest', 'neck', 'head', 'engine', 'plow', 'driver', 'points',
           'ski', 'lodge', 'heat', 'whole', 'time', 'survived', 'comments', 'day', 'one', 'two', 'three', 'four', 'instinct'}
    res = []
    for g in out:
        keys = [k for k in g if WORDS[k][0].strip('.,?!').lower() in KEY]
        res.append((g, keys[-1] if keys else None))
    return res
CH = chunks()

def caption(d, t):
    g = next((g for g in CH if t_of(g[0][0]) - 0.05 <= t < (WORDS[g[0][-1]][2] / 1000 + 0.35)), None)
    if not g: return
    words, hi = g
    k = min(1, pop(t, t_of(words[0]) - 0.05, 0.18))
    size = 76 * k
    texts = [WORDS[i][0].upper() for i in words]
    widths = [c.tw(s, size) for s in texts]; gap = 22 * k
    x = W / 2 - (sum(widths) + gap * (len(texts) - 1)) / 2
    for i, s, w_ in zip(words, texts, widths):
        d.text((P(x), P(CAP_Y)), s, font=c.font(size), fill=HI if i == hi else WHITE, anchor='lm',
               stroke_width=P(7 * k), stroke_fill=INK)
        x += w_ + gap

# ---------- cards ----------
def card_bg(im):
    im.paste(Image.new('RGB', (W, H), CREAM))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 26):  # faint halftone dots, like the comic panels
        for x in range((y // 26 % 2) * 13, W, 26): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(232, 225, 210))

def card(d, kind, u):
    """Card contents in the middle band; u = time since it opened."""
    k = min(1, pop(u, 0, 0.3))
    cx, top = 540, 700
    if kind == 'supplies':
        c.ctext(d, cx, top, 'SUPPLIES  ·  DAY 1', 54 * k)
        rows = [('Food', '3 days', (214, 120, 60), 3), ('Water', '4 gallons', (60, 130, 220), 4), ('Heat', 'fireplace', (230, 120, 40), 1),
                ('Stove', 'gas', (130, 130, 140), 1)]
        for j, (lab, val, col, n) in enumerate(rows):
            kk = min(1, pop(u, 0.25 + j * 0.45, 0.25))
            if kk <= 0.05: continue
            y = top + 110 + j * 120
            c.text(d, 170, y, lab, 40, (90, 90, 100), 'lm')
            for b in range(n):
                rrect(d, 380 + b * 70, y - 28 * kk, 430 + b * 70, y + 28 * kk, r=8, fill=col, w=5)
            c.text(d, 910, y, val, 44 * kk, INK, 'rm')
    elif kind.startswith('tip'):
        title, lines, bad = {
            'tip_co': ('NEVER HEAT WITH', ['a gas oven, grill or camp stove', 'They make carbon monoxide:', 'no color, no smell, deadly'], True),
            'tip_snow': ("DON'T EAT SNOW", ['It cools your body from inside', 'Melt it over the fire,', 'then boil it before drinking'], True),
            'tip_core': ('TOO COLD? WARM THE CORE', ['chest  ·  neck  ·  head first', 'Then wrap up in dry blankets', 'Get to a warm room'], False)}[kind]
        rrect(d, 80, top - 60, 1000, top + 470, r=30, fill=WHITE, w=8)
        rrect(d, 300, top - 100, 780, top - 20, r=12, fill=RED if bad else (40, 150, 90), w=6)
        c.ctext(d, cx, top - 60, 'SURVIVAL TIP', 46, WHITE)
        c.ctext(d, cx, top + 50, title, 56 * k, RED if bad else (30, 120, 70))
        for j, l in enumerate(lines):
            kk = min(1, pop(u, 0.3 + j * 0.35, 0.25))
            if kk > 0.05: c.text(d, cx, top + 160 + j * 92, l, 44 * kk, INK)
        c.text(d, cx, top + 430, SRC, 30, (120, 120, 130))
        icon = {'tip_co': '!', 'tip_snow': '!', 'tip_core': '+'}[kind]  # '+' = first aid; the comic font has no check mark
        circ(d, 940, top - 60, 44 * k, fill=YEL, w=6); c.ctext(d, 940, top - 60, icon, 56 * k, INK)
    else:  # end card
        c.ctext(d, cx, top + 40, 'WOULD YOU', 92 * k, INK)
        c.ctext(d, cx, top + 150, 'HAVE SURVIVED?', 92 * k, RED)
        c.text(d, cx, top + 280, 'Tell me in the comments 👇'.replace(' 👇', ''), 46, INK)
        c.sign(d, cx, top + 410, 'FOLLOW FOR MORE', min(1, pop(u, 0.8)), 58)
        c.text(d, cx, top + 520, SRC, 30, (120, 120, 130))

# ---------- the wide picture with the cast ----------
def pic_layer(kind, u, dur, t):
    """The 16:9 picture for this moment, with 'you' drawn in, as a W x PH image."""
    src, bd = wide(IMG[kind], TINT.get(kind))
    if kind in FOCUS:
        (fx0, fy0), (fx1, fy1), z0, z1 = FOCUS[kind]; e = min(1, u / max(0.1, dur - 0.6)); e = e * e * (3 - 2 * e)
        fx, fy, z = fx0 + (fx1 - fx0) * e, fy0 + (fy1 - fy0) * e, z0 + (z1 - z0) * e
    else:
        fx, fy, z = src.width / 2, src.height / 2, 1.0 + 0.06 * u / dur  # slow push-in
    cw, ch = src.width / z, src.height / z
    x0 = min(max(fx - cw / 2, 0), src.width - cw); y0 = min(max(fy - ch / 2, 0), src.height - ch)
    pic = src.resize((W, PH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
    sc = W / cw
    M = lambda x, y: ((x - x0) * sc, (y - y0) * sc)  # picture point -> panel point
    lay = Image.new('RGBA', (W * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = 0.5 * sc / (W / src.width)  # people grow with the zoom
    shiver = math.sin(t * 40) * 2.5
    if kind == 'blizzard':
        walk = min(1, u / 6.5); sw = math.sin(t * 9) * 16 if walk < 1 else 0  # legs stop when she does
        cast(d, YOU, *M(300 + 520 * walk, 760), s=s, la=-25 - sw, ra=25 + sw, ll=-6 + sw, rl=6 - sw, look=1, face='worried', t=t)
    elif kind == 'oven':
        reach = min(1, u / 1.5)
        cast(d, YOU, *M(1150 + shiver, 740), s=s * 1.3, la=-30, ra=30 + 75 * reach, look=1, face='worried', t=t)  # reaching for the oven knob
        if u > 1.5: starburst(d, *M(980, 160), 0.8 * min(1, pop(u, 1.5)), '?')
    elif kind == 'one_room':
        x, y = M(560, 700)
        p = cast(d, YOU, x, y, s=s * 1.3, la=-35, ra=35, look=-1, face='smile', t=t)
        layers(d, p, s * 1.3)
        if u > 2.0: starburst(d, *M(960, 120), 0.7 * min(1, pop(u, 2.0)), 'SHUT!')  # the door to the rest of the cabin
    elif kind == 'snow':
        x, y = M(560, 760)
        p = cast(d, YOU, x, y, s=s, la=-30, ra=110, look=1, face='smile' if u < 5 else 'o', t=t)
        circ(d, p['rh'][0], p['rh'][1] - 8, 22 * s, fill=WHITE, w=4 * s)  # the handful of snow
    elif kind == 'cold':
        cast(d, YOU, *M(420 + shiver, 760), s=s * 1.3, la=-45, ra=45, look=-1, face='scared', t=t)  # hunched, shaking
    elif kind == 'plow':
        cast(d, YOU, *M(300, 560), s=s, la=-30, ra=125, look=1, face='big', t=t)  # waving at the plow
    elif kind == 'lodge':
        if u > 1.0: starburst(d, *M(1180, 120), 0.9 * min(1, pop(u, 1.0)), '?!')
    if kind in ('blizzard', 'snow'):  # snow blowing across the picture
        rnd = random.Random(7)
        for _ in range(90):
            x = (rnd.random() * W * 1.3 + t * (260 + rnd.random() * 200)) % (W * 1.2) - 60
            y = (rnd.random() * PH + t * (90 + rnd.random() * 60)) % PH
            r = 2 + rnd.random() * 4
            d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 255, 255, 200))
    pic.alpha_composite(lay.reduce(S))
    return pic, bd

def layers(d, p, s):
    """Loose layers: a knit beanie with a bobble and a thick scarf."""
    hx, hy = p['head']; hr = 84 * s
    d.chord([P(hx - hr * 1.02), P(hy - hr * 1.25), P(hx + hr * 1.02), P(hy + hr * 0.05)], 180, 360, fill=(200, 70, 60), outline=INK, width=P(6 * s))
    rrect(d, hx - hr * 1.04, hy - hr * 0.7, hx + hr * 1.04, hy - hr * 0.48, r=6 * s, fill=(230, 220, 200), w=5 * s)  # cuff, above the eyes
    circ(d, hx, hy - hr * 1.3, 20 * s, fill=(230, 220, 200), w=5 * s)  # bobble
    rrect(d, hx - 50 * s, hy + hr * 0.95, hx + 50 * s, hy + hr * 1.3, r=12 * s, fill=(60, 110, 200), w=5 * s)  # scarf
    rrect(d, hx + 18 * s, hy + hr * 1.1, hx + 44 * s, hy + hr * 2.2, r=8 * s, fill=(60, 110, 200), w=5 * s)  # scarf end

def frame(t):
    k, t0, t1 = scene_at(t); _, kind, data = SC[k]; u = t - t0
    im = Image.new('RGB', (W, H), CREAM)
    if kind == 'pic':
        pic, bd = pic_layer(data, u, t1 - t0, t)
        im.paste(bd)
        e = min(1, u / 0.25)  # quick slide-in on each new picture
        im.paste(pic.convert('RGB'), (0, int(PY0 + (1 - e) * 40)))
        d = ImageDraw.Draw(im)
        d.rectangle([0, PY0, W - 1, PY0 + PH], outline=INK, width=8)
    else:
        card_bg(im)
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if kind == 'card': card(d, data, u)
    # series header and day badge
    c.caption_box(d, 52, 232, ['COULD YOU SURVIVE?'], 44)
    day = max(n for tt, n in DAYS if tt <= t + 0.05)
    tday = max(tt for tt, n in DAYS if tt <= t + 0.05)
    kd = min(1.15, pop(t, tday, 0.3)) if t > 0.05 else 1
    rrect(d, W - 60 - 190 * kd, 232, W - 60, 232 + 64, r=10, fill=RED, w=6)
    c.ctext(d, W - 60 - 95 * kd, 264, f'DAY {day}', 40 * kd, WHITE)
    caption(d, t)
    im = im.convert('RGBA'); im.alpha_composite(ov.reduce(S))
    return im.convert('RGB')

def render():
    os.makedirs(HERE + '/out', exist_ok=True)
    n = math.ceil(END * FPS)
    tmp = HERE + '/out/video.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    pw = HERE + '/out/pop.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', "aevalsrc='0.3*sin(2*PI*(420+2600*t)*t)*exp(-30*t)':d=0.16:s=44100", '-ac', '2', pw], check=True)
    pops = [s[0] for s in SC if s[1] == 'card'] + [tt for tt, _ in DAYS[1:]]
    ins = ['-i', VOICE] + sum([['-i', pw] for _ in pops], [])
    filt = ['[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=3dB[a0]'] + [f'[{j + 2}:a]adelay={int(tp * 1000)}:all=1[a{j + 1}]' for j, tp in enumerate(pops)]
    fc = ';'.join(filt) + ';' + ''.join(f'[a{j}]' for j in range(len(pops) + 1)) + f'amix=inputs={len(pops) + 1}:normalize=0,apad=whole_dur={END}[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-t', str(END), '-movflags', '+faststart', HERE + '/Could You Survive - Snowed In (demo).mp4'], check=True)

if __name__ == '__main__':
    assert len(CH) and SC == sorted(SC, key=lambda s: s[0]), 'scenes out of order'
    if sys.argv[1] == 'preview':
        ts = [1.5, 6, 11, 16.5, 22, 33, 39, 45, 54, 60, 66, 75, 81.5]
        ims = [frame(t).reduce(4) for t in ts]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for k, im in enumerate(ims): sheet.paste(im, (270 * k, 0))
        sheet.save(HERE + '/out_preview.png')
    else:
        render()
