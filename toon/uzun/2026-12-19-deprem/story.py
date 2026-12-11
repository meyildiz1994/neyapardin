"""Uzun video u02: Deprem, enkaz altında 72 saat. Yatay 16:9 (TOON_ASPECT=h), ~7 dk.
Ses 10 bölüm (b00..b09); bölüm aralarında GAP sn başlık çekimi. Her senaryo satırı = bir çekim (2-6 sn), geçişler cut.
Zamanlar satirlar.txt'den (ElevenLabs kelime zamanlarından satır başları)."""
from toon_story import *
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, GAP, LEAD, TAIL = 30, 1.8, .4, 1.6
SHADOW = True
CH = []
for l in open(HERE / 'satirlar.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip():
        continue
    q = l.split()
    CH.append((q[0], float(q[1]), [float(x) for x in q[2:]]))
T, t = [], LEAD
for i, (_, d, _) in enumerate(CH):
    if i:
        t += GAP
    T.append(t)
    t += d
END = t + TAIL
LEN = int(round(END * FPS))


def F(s):
    return int(round(s * FPS))


def on(f, f0, d=6):
    return ease((f - f0) / d)


def shake(a, b, amp=1.2, every=3):
    return [(f, amp * (1 if (f // every) % 2 else -1) * (.6 + .4 * math.sin(f * .37))) for f in range(a, b + 1, every)]


# ---------------------------------------------------------------- konumlar
EX = -60                     # enkaz seti
MERT_BED = dict(x=1.0, y=2.35, z=-.45)
MERT_ENK = dict(x=EX, y=1.1, z=-.6)
SLEEP = dict(eyes='shut', mouth='line')
COVER = dict(eyes='shut', mouth='line', hand_l=(470, 420), hand_r=(730, 420), brows='sad')
SHUT = dict(eyes='shut', mouth='line', brows='sad')
SHOUT = dict(eyes='ring', mouth='wide', brows='up')


def mert(where, pose='idle', talk=None, **kw):
    d = dict(id='A', seed=.3, pose=pose, **(MERT_BED if where == 'bed' else MERT_ENK if where == 'enk' else {}))
    d.update(kw)
    if talk:
        d['talk'] = talk
    return d


def mk(kind, a, b, pose='idle', plates=(), keep=(), fx=None, talk=False):
    """Bir çekim. plates: çekim başında (+4 kare) açılan levhalar; keep: baştan açık levhalar."""
    tk_ = (a, b) if talk else None

    def vis(f):
        d = {k: 1 for k in keep}
        d.update({k: on(f, a + 4) for k in plates})
        return d
    ex = dict(vis=vis)
    if fx:
        ex['fx'] = fx
    c = []
    if kind == 'sehir':
        cam = push((60.0, -7.0, 1.5), (60, 12, 4.2), a, b, pct=.2)
        lens = 24
    elif kind in ('oda_wide', 'oda_wide_shake', 'oda_recap'):
        cam = push((0.3, -4.6, 1.7), (0.4, 2.5, 1.7), a, b, pct=.12)
        lens = 24
        if kind == 'oda_wide' and pose == 'sleep':
            c = [mert('bed', SLEEP)]
        elif pose:
            c = [mert(None, pose, x=.35, y=1.0, talk=tk_)]
        if kind == 'oda_wide_shake':
            cam['roll'] = shake(a, b)
    elif kind in ('oda_bed', 'oda_bed_shake'):
        cam = push((1.05, -.9, 1.25), (1.0, 2.4, .95), a, b, pct=.15)
        lens = 30
        c = [mert('bed', pose)]
        if kind == 'oda_bed_shake':
            cam['roll'] = shake(a, b, 1.6)
    elif kind == 'oda_tablo':
        cam = push((2.3, -.8, 1.8), (2.6, 3, 1.8), a, b, pct=.1)
        lens = 30
        cam['roll'] = shake(a, b, 1.4)
        ex['objs'] = lambda f: dict(tablo=dict(loc=(2.6, 3.05 - .05 * ease((f - a - 40) / 12), 2.2 - 1.9 * ease((f - a - 40) / 10)),
                                               rot=(0, 25 * ease((f - a - 40) / 10), 0)))
    elif kind == 'oda_door':
        cam = push((-2.4, -1.6, 1.55), (-3.1, 3, 1.2), a, b, pct=.25)
        lens = 28
        cam['roll'] = shake(a, b, 1.6)
    elif kind in ('oda_floor', 'oda_floor_close'):
        if kind == 'oda_floor':
            cam = push((1.0, -2.6, 1.3), (1.2, 2.0, .9), a, b, pct=.12)
            lens = 26
        else:
            cam = push((1.9, -.6, 1.15), (1.95, 2.4, .95), a, b, pct=.15)
            lens = 30
        c = [mert(None, COVER, x=1.95, y=2.4, z=-.75)]
        cam['roll'] = shake(a, b, 1.2)
    elif kind == 'oda_window':
        cam = push((-1.2, -1.2, 1.7), (-1.4, 3, 2.0), a, b, pct=.2)
        lens = 28
        cam['roll'] = shake(a, b, .9)
    elif kind == 'oda_stand':
        cam = push((-.1, 1.1, 1.05), (-.1, 2.6, .75), a, b, pct=.25)
        lens = 32
    elif kind == 'enk_close':
        cam = push((EX + .12, -1.0, .8), (EX, 1.1, .9), a, b, pct=.15)
        lens = 30
        c = [mert('enk', pose, talk=tk_)]
    elif kind == 'enk_med':
        cam = push((EX - .3, -1.7, 1.0), (EX, 1.5, 1.05), a, b, pct=.12)
        lens = 24
        c = [mert('enk', pose, talk=tk_)]
    elif kind in ('enk_wide', 'enk_wide_pull'):
        f_ = pull if kind == 'enk_wide_pull' else push
        cam = f_((EX + .4, -3.0, 1.3), (EX, 2, 1.15), a, b, pct=.15)
        lens = 22
        if pose:
            c = [mert('enk', pose)]
    elif kind == 'enk_shake':
        cam = push((EX - .3, -1.7, 1.0), (EX, 1.5, 1.05), a, b, pct=.12)
        lens = 24
        c = [mert('enk', pose)]
        cam['roll'] = shake(a, b, 1.0)
    elif kind == 'enk_pipe':
        cam = push((EX + 1.25, -.5, .6), (EX + .9, 1.7, .4), a, b, pct=.2)
        lens = 28
        ex['fx'] = lambda f, a=a: dict(x=EX + .9, y=1.6, z=.0, items=[it for k in range(4) for it in burst('impact', f, a + 12 + k * 18, 600, 1500, 260, k + 1)])
    elif kind == 'enk_phone':
        cam = push((EX + .45, -.35, 1.0), (EX + .45, .5, .53), a, b, pct=.2)
        lens = 34
    elif kind == 'enk_sms':
        cam = push((EX + 4.75, -9.0, 1.45), (EX + 4.75, -6.0, 1.45), a, b, pct=.15)
        lens = 32
    elif kind == 'enk_hand':
        cam = push((EX + .2, -1.4, 1.0), (EX + .3, 1.2, 1.15), a, b, pct=.12)
        lens = 28
        c = [mert('enk', pose), dict(id='B', x=EX + 1.05, y=1.5, z=[(a, -1.6), (a + 30, -.6)], seed=1.1, pose='reach')]
        ex['vis'] = lambda f, v=vis: dict(v(f), enk_beam=on(f, a))
    elif kind == 'dis_wide':
        cam = push((120.0, -8.0, 2.2), (120, 5, 1.6), a, b, pct=.12)
        lens = 24
        c = [dict(id='B', x=118.6, y=1.2, seed=1.1, pose=pose or 'idle'), dict(id='C', x=121.3, y=1.6, seed=2.0, pose='think')]
    elif kind == 'dis_med':
        cam = push((119.4, -3.2, 1.45), (119.2, 1.5, 1.4), a, b, pct=.15)
        lens = 28
        c = [dict(id='B', x=118.9, y=1.0, seed=1.1, pose=pose or 'idle', **(dict(talk=tk_) if tk_ else {})), dict(id='C', x=120.1, y=1.6, seed=2.0, pose='think')]
    elif kind == 'dis_out':
        cam = push((120.2, -4.4, 1.5), (120, 2, 1.3), a, b, pct=.15)
        lens = 26
        c = [dict(id='B', x=118.9, y=1.3, seed=1.1, pose='cheer'), dict(id='A', x=120, y=1.6, z=[(a, -1.4), (a + 60, 0)], seed=.3, pose='slump'),
             dict(id='C', x=121.1, y=1.3, seed=2.0, pose='happy')]
    elif kind == 'dis_amb':
        cam = push((123.0, -5.6, 1.5), (124.0, -1.0, 1.3), a, b, pct=.15)
        lens = 26
        c = [dict(id='A', x=123.2, y=-1.6, seed=.3, pose='happy'), dict(id='C', x=122.2, y=-1.2, seed=2.0, pose='cheer')]
    else:
        raise ValueError(kind)
    return shot(kind.split('_')[0], **cam, lens=lens, cards=c, **ex)


# ---------------------------------------------------------------- bölüm planı: (başlık çekimi), satır başına çekim
TITLE = [('sehir', None), ('oda_wide', 'sleep'), ('enk_wide', 'slump'), ('enk_wide', SHUT), ('enk_wide', 'slump'), ('enk_wide', 'slump'),
         ('enk_wide', SHUT), ('enk_wide', 'slump'), ('dis_wide', 'idle'), ('oda_recap', 'happy')]
R = ['r0', 'r1', 'r2', 'r3', 'r4', 'r5']
PLAN = [
    [('sehir', None, ['t0']), ('oda_bed_shake', 'shock'), ('enk_wide', 'slump'), ('enk_close', 'think', ['q_enk']), ('dis_wide', 'idle')],
    [('oda_tablo', None), ('oda_bed_shake', 'shock'), ('oda_door', None), ('oda_wide_shake', 'shock'), ('oda_wide', 'think', ['q_oda']),
     ('oda_wide_shake', 'shock', ['a1']), ('oda_floor', None, (), ['a1']), ('oda_floor_close', None), ('oda_floor_close', None), ('oda_window', None)],
    [('enk_shake', 'shock', (), (), 'dust'), ('enk_close', SHUT), ('enk_close', 'shock'), ('enk_med', 'grit'), ('enk_wide_pull', 'slump'),
     ('enk_close', 'think', ['i_gaz']), ('enk_med', 'reach'), ('enk_close', 'think', ['q_enk']), ('enk_med', 'shock', ['a2']),
     ('enk_close', 'explain', (), ['a2']), ('enk_phone', None)],
    [('enk_phone', None), ('enk_wide', 'idle'), ('enk_close', 'grit', (), (), 'dust'), ('enk_close', SHUT), ('enk_med', 'slump'),
     ('enk_shake', 'grit', (), (), 'dust'), ('enk_wide', 'idle'), ('enk_close', 'think'), ('dis_wide', 'idle'), ('enk_close', 'think', ['q_enk']),
     ('enk_med', SHOUT), ('enk_pipe', None, ['a3']), ('dis_med', 'think'), ('enk_med', 'idle', (), ['a3']), ('enk_close', 'idle')],
    [('enk_phone', None, ['i_pil31']), ('enk_close', 'slump'), ('enk_close', 'think', ['q_enk']), ('enk_med', 'explain', ['a4']),
     ('enk_wide', 'idle', (), ['a4']), ('enk_sms', None), ('enk_sms', None), ('enk_phone', None), ('enk_close', 'idle')],
    [('enk_wide', 'slump'), ('dis_wide', 'grit'), ('enk_pipe', None), ('enk_close', 'slump'), ('oda_stand', None), ('enk_med', 'reach'),
     ('enk_close', 'think', ['q_enk']), ('enk_med', 'explain', ['a5']), ('enk_close', 'idle', (), ['a5']), ('enk_close', 'happy')],
    [('enk_wide', 'slump'), ('enk_close', SHUT), ('enk_close', dict(eyes='ring', mouth='o', sweat=True, brows='sad')), ('enk_med', 'shock'),
     ('enk_close', SHUT, ['a6']), ('enk_close', 'happy'), ('enk_wide', 'idle')],
    [('enk_phone', None, ['i_pil9']), ('dis_med', 'point_r', (), (), None, True), ('dis_wide', 'idle'), ('dis_med', 'think'),
     ('enk_close', 'think', ['q_enk']), ('enk_pipe', None, ['a7']), ('enk_close', SHOUT, (), (), None, True), ('enk_med', 'happy', ['i_kopek']),
     ('dis_med', 'point_r', (), (), None, True), ('enk_close', SHOUT, (), (), None, True), ('dis_med', 'point_r', (), (), None, True)],
    [('dis_wide', 'grit'), ('enk_hand', 'shock'), ('enk_med', 'grit'), ('enk_close', 'think', ['q_enk']), ('enk_med', 'idle', ['a8']),
     ('enk_hand', 'idle', (), ['a8']), ('dis_out', None), ('dis_amb', None)],
    [('oda_recap', 'happy')] + [('oda_recap', 'explain', [R[i]], R[:i]) for i in range(6)] +
    [('oda_stand', None, (), R), ('oda_recap', 'point_r', ['cta'], R)],
]
FX = dict(dust=lambda a: (lambda f: dict(x=EX, y=1.2, z=0, items=burst('dust', f, a + 2, 600, 900, 900, 2))))

SHOTS = []
for ci, (name, dur, starts) in enumerate(CH):
    t0 = T[ci]
    if ci:
        kind, pose = TITLE[ci]
        a, b = F(t0 - GAP), F(t0)
        SHOTS.append((mk(kind, a, b, pose, keep=[f't{ci}']), a, b))
    plan = PLAN[ci]
    assert len(plan) == len(starts), (name, len(plan), len(starts))
    for j, spec in enumerate(plan):
        kind, pose = spec[0], spec[1]
        plates = spec[2] if len(spec) > 2 else ()
        keep = spec[3] if len(spec) > 3 else ()
        fxk = spec[4] if len(spec) > 4 else None
        talk = spec[5] if len(spec) > 5 else False
        a = 0 if (ci == 0 and j == 0) else F(t0 + starts[j])
        b = F(t0 + starts[j + 1]) if j + 1 < len(starts) else (F(t0 + dur) if ci + 1 < len(CH) else LEN)
        if ci == 0 and j == 0:
            keep = ['t0']
            plates = ()
        SHOTS.append((mk(kind, a, b, pose, plates, keep, FX[fxk](a) if fxk else None, talk), a, b))
JOINS = {b: dict(kind='cut') for _, _, b in SHOTS[:-1]}
