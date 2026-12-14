"""Dance demo: the "In this town everybody goes out partying... except me" trend, with Mia and Hale.
No narration: the trend sound is added in TikTok. A light beat is baked in for review only.
Usage: make.py preview | render"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, INK, WHITE, RED, YEL, W, H, FPS, S
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BPM = 120; BEAT = 60 / BPM
CUT1, CUT2, END = 3.5, 7.5, 10.0  # street party | at home "except me" | HUSS! freeze
ONE = (26, 60, 1054, 1860)
random.seed(7)
# random one-off partygoers (new faces, per the runbook)
EXTRAS = [(c.girl, dict(skin=(150, 100, 70), hair='curly', hair_col=(30, 24, 22), shirt=(240, 60, 140), bottom='skirt', bottom_col=(30, 30, 40), clip=None, pearls=False)),
          (c.guy, dict(skin=(236, 200, 170), hair='buzz', hair_col=(200, 170, 90), shirt=(60, 200, 220), top='tee')),
          (c.girl, dict(skin=(226, 186, 150), hair='ponytail', hair_col=(240, 210, 120), shirt=(250, 220, 60), bottom='pants', bottom_col=(40, 40, 60), clip=None, pearls=False)),
          (c.guy, dict(skin=(110, 72, 50), hair='curly', hair_col=(20, 20, 20), shirt=(170, 90, 230), top='hoodie')),
          (c.girl, dict(skin=(240, 214, 196), hair='bun', hair_col=(120, 60, 30), shirt=(90, 220, 120), bottom='skirt', bottom_col=(200, 40, 60), clip=None, pearls=False))]

def club_dance(b, k):
    """Generic party moves, offset per dancer: arms pump on the beat."""
    ph = (b + k * 0.37) * math.pi
    up = abs(math.sin(ph))
    return dict(la=-20 - 140 * up, ra=20 + 140 * abs(math.sin(ph + 1.3)), ll=-6 - 16 * up, rl=6 + 16 * up, lean=16 * math.sin(ph))

def dumb_dance(b, alt):
    """The stupid dance: stiff flailing arms on every beat, one leg kicking, a wobbly lean, perfectly serious faces."""
    beat, f = int(b), b % 1
    hit = 1 - min(1, f * 2.5)  # snaps into each pose on the beat
    poses = [(-150, 30, -40, 6), (-20, 150, -6, 40), (-150, 150, -6, 6), (40, -40, -30, 30)]
    la, ra, ll, rl = poses[(beat + alt) % 4]
    return dict(la=la, ra=ra, ll=ll, rl=rl, lean=18 * math.sin(b * math.pi) + 10 * hit)

def frame(t):
    im = Image.new('RGB', (W, H), c.PAPER)
    b = t / BEAT
    if t < CUT1: c.paste_panel(im, ONE, 'street', (540, 900), ((180, 40, 200, 60) if int(b * 2) % 2 else (40, 80, 220, 60)))
    elif t < CUT2: c.paste_panel(im, ONE, 'bedroom', (540, 900))
    else: c.speed_panel(im, ONE, (250, 200, 40), (255, 220, 80))
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t < CUT1:
        for k, (fn, kw) in enumerate(EXTRAS):
            x = 150 + k * 195; y = 1690 + (k % 2) * 150 - 60 * abs(math.sin((b + k * 0.37) * math.pi))
            fn(d, x, y, s=0.95, face='big' if k % 2 else 'smile', look=0, t=t, **{**kw, **club_dance(b, k)})
        sign(d, 540, 560, 'IN THIS TOWN', min(1, pop(t, 0.1)), 70, WHITE, INK)
        if t > 1.2: sign(d, 540, 720, 'EVERYBODY GOES OUT', min(1, pop(t, 1.2)), 58, YEL, INK)
        if t > 2.2: sign(d, 540, 870, 'PARTYING...', min(1, pop(t, 2.2)), 58, YEL, INK)
    elif t < CUT2:
        tt = t - CUT1
        # at home: Hale vacuums, Mia folds laundry, both doing the dumbest dance alive, totally serious
        bob = 50 * abs(math.sin(b * math.pi))
        p = c.cast(d, 'hale', 300, 1840 - bob, s=1.35, face='flat', look=0, t=t, **dumb_dance(b, 0))
        line(d, [(p['rh'][0], p['rh'][1]), (520, 1800)], 12, (90, 90, 100))  # vacuum handle
        rrect(d, 480, 1780, 620, 1840, r=16, fill=(220, 60, 60), w=7)
        c.cast(d, 'mia', 790, 1840 - bob, s=1.35, face='flat', look=0, t=t, pj=True, **dumb_dance(b, 2))
        rrect(d, 900, 1760, 1040, 1850, r=12, fill=(240, 240, 250), w=6)  # laundry basket
        sign(d, 540, 600, '...EXCEPT ME', min(1, pop(tt, 0.05)), 80, RED, WHITE)
    else:
        tt = t - CUT2
        # the freeze: both hit the same pose and hold it
        pose = dict(la=-150, ra=150, ll=-30, rl=30, lean=0)
        c.cast(d, 'hale', 300, 1840, s=1.4, face='smug', look=1, t=t, **pose)
        c.cast(d, 'mia', 790, 1840, s=1.4, face='smug', look=-1, t=t, pj=True, **pose)
        starburst(d, 540, 760, min(1, pop(tt, 0.0, 0.2)) * 2.4, 'HUSS!')
    d.rectangle([P(26), P(60), P(1054), P(1860)], outline=INK, width=P(10))
    im = im.convert('RGBA'); im.alpha_composite(ov.reduce(S))
    z = 1 + (0.06 * max(0, 1 - (b % 1) * 3) if t < CUT2 else 0.12 * max(0, 1 - (t - CUT2) * 4))  # bump on every beat, punch on HUSS
    w, h = W / z, H / z
    return im.convert('RGB').resize((W, H), Image.BILINEAR, box=(W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2))

if __name__ == '__main__':
    out = HERE + '/out'; os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ['preview']:
        picks = [1.0, 3.0, 4.0, 4.5, 6.0, 8.0]
        ims = [frame(t).resize((360, 640)) for t in picks]
        sheet = Image.new('RGB', (360 * len(ims), 640), 'white'); [sheet.paste(x, (360 * j, 0)) for j, x in enumerate(ims)]
        sheet.save(out + '/preview.png'); print('preview ok')
    else:
        tmp = out + '/video.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for n in range(int(END * FPS)): p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0
        # review beat: kick on every beat, hat on the off-beat, a hit on HUSS (replace with the trend sound in TikTok)
        beat = (f"aevalsrc='0.8*sin(2*PI*55*mod(t,{BEAT}))*exp(-18*mod(t,{BEAT}))*lt(t,{CUT2})"
                f"+0.15*(random(0)-0.5)*exp(-60*mod(t+{BEAT/2},{BEAT}))*lt(t,{CUT2})"
                f"+0.9*sin(2*PI*80*(t-{CUT2}))*exp(-6*(t-{CUT2}))*gte(t,{CUT2})':d={END}:s=44100")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-f', 'lavfi', '-i', beat, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', HERE + '/short.mp4'], check=True)
        print('rendered', END, 's')
