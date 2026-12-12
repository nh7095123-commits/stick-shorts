"""Room 9, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import pop, sign, starburst, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('p1', os.path.join(HERE, '..', '017-room-nine-p1', 'make.py'))
p1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(p1)  # the story's props

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
CAPTION_Y = {0: 1050}
PART, HOOK, END_CARD, END_Y = 2, ['A TIP', 'FROM 1962'], 'FOLLOW FOR PART 3', 900
SCENES = [
    [('nervous', 'So at 3 AM, the hotel switchboard rang from Room 9, and my hotel only has eight rooms.')],
    [('dramatic whisper', 'I left the towels by the wallpaper at the end of the hall.')],
    [('scared', 'Ten minutes later, they were gone.')],
    [('gasps', 'In their place, a folded note and a silver coin from 1962.'), ('gasps', 'The note said, "Thank you, dear. You\'re new."')],
    [('creeped out', 'In the morning, I asked the owner about Room 9.')],
    [('dramatic whisper', 'He went pale.'), ('dramatic whisper', '"We walled it up sixty years ago."')],
    [('scared', 'Then he whispered, "Did you take her the towels?"')],
]
ONE, TOP, BOT = p1.ONE, p1.TOP, p1.BOT
LIFT, MORNING = p1.LIFT, p1.MORNING
FLOOR = (540, 960)  # where the towels sat: the floor at the foot of the end wall (r9_hall_night)

def panels(i, t, T):
    if i == 0: return [(TOP, 'r9_desk_night', (345, 427), LIFT, 2.2), (BOT, 'r9_hall_night', (540, 900), LIFT, 1.8)]
    if i in (1, 2): return [(ONE,) + p1.HALL_CLOSE]
    if i == 3: return [(ONE, 'r9_hall_night', FLOOR, LIFT, 3.4)]
    if i in (4, 5): return [(ONE, 'r9_desk_night', (420, 600), MORNING, 2.2)]
    return [(ONE, 'r9_desk_night', (560, 400), MORNING, 3.0)]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['words'][16][0]],
            lambda: [g[0]['words'][3][0]],
            lambda: [g[0]['words'][0][0], g[0]['words'][5][0]],
            lambda: [g[0]['words'][5][0], g[0]['words'][9][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][8][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][4][0]],
            lambda: [g[0]['words'][6][0]]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'whoosh')], 3: lambda: [(pp[1], 'beep')]}.get(i, list)()

def floor_xy(M):
    x, y = M(*FLOOR); return x, y

def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # sound-off hook: lamp 9 glowing above; below, where the towels were, only a folded note and a silver coin
        p1.switchboard(d, c.MAP[0], lit9=True, t=t)
        M = c.MAP[1]; p1.wallpaper(d, M, pan=BOT)
        x, y = floor_xy(M)
        p1.note(d, x - 90, y + 50, 240)
        p1.coin(d, x + 130, y + 60, 52)
        if t > pp[0]: sign(d, 800, 1290, '8 ROOMS', min(1, pop(t, pp[0])), 48, YEL, INK)
    elif i in (1, 2):
        # she leaves the towels at the foot of the wall and steps back; ten minutes later they're gone
        M = c.MAP[0]; p1.wallpaper(d, M)
        x, y = floor_xy(M)
        gone = i == 2 and t > pp[1]
        if not gone: p1.towels(d, x, y + 10, 1.4)
        c.cast(d, 'mia', 860, 1840, s=1.45, look=-1, face=f, t=t, la=-14, ra=14)
        if i == 1 and t > pp[0]: sign(d, x, y - 150, 'TOWELS HERE', min(1, pop(t, pp[0])), 46, YEL, INK)
        if i == 2:
            if t > pp[0]: sign(d, 300, 400, '3:10 AM', min(1, pop(t, pp[0])), 60, (20, 20, 26), (255, 80, 60))
            if gone: starburst(d, x, y - 60, min(1, pop(t, pp[1])) * 0.75, 'GONE')
    elif i == 3:
        # close on the floor: the folded note, then the 1962 coin; then what the note says
        M = c.MAP[0]; p1.wallpaper(d, M)
        x, y = 540, 1150
        lines = ['Thank you, dear.', "You're new."] if t > pp[2] else None
        p1.note(d, x - 40, y, 640 if lines else 520, min(1, pop(t, pp[0])) if t > pp[0] else 0, lines)
        if t > pp[1]: p1.coin(d, 820, 1500, 120, min(1, pop(t, pp[1])))
    elif i in (4, 5):
        # morning at the desk: Mia asks Mr. Bell about Room 9; he goes pale; walled up sixty years ago
        pale = i == 5 and t > pp[0]
        top = c.MAP[0](0, p1.COUNTER)[1]
        p1.clipped(d, (0, 0, 1080, top), lambda ld: p1.bell(ld, 720, 1250 + 350 * 1.6, s=1.6, look=-1, t=t, pale=pale,
                                                          face='worried' if i == 5 else 'smile', la=-15, ra=15))
        c.cast(d, 'mia', 280, 1840, s=1.3, look=1, face=f, t=t, la=-20, ra=30)
        if i == 4 and t > pp[0]: sign(d, 300, 900, 'ROOM 9?', min(1, pop(t, pp[0])), 56, WHITE, INK)
        if pale: starburst(d, 880, 960, min(1, pop(t, pp[0])) * 0.55, 'PALE')
        if i == 5 and t > pp[1]: sign(d, 540, 560, 'WALLED UP 60 YEARS AGO', min(1, pop(t, pp[1])), 50, RED, WHITE)
    else:
        # close on Mr. Bell, pale, whispering across the desk
        p1.clipped(d, ONE, lambda ld: p1.bell(ld, 540, 1380 + 350 * 2.2, s=2.2, look=0, t=t, pale=True, face='worried', la=-10, ra=10))
        if t > pp[0]: sign(d, 840, 1120, 'HER?', min(1, pop(t, pp[0])), 70, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .8), (2, .9), (3, .5), (3, .95), (4, .9), (5, .95), (6, .99)])
