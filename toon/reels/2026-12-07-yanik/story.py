"""Yanık Short (36 sn ses + 1 sn kuyruk). Sakin kurgu: 5 çekim, hepsi 5 sn'den uzun, geçişler cut/dissolve, levhalar yumuşak açılır (overshoot yok)."""
from toon_story import *

LEN = 1125
SHADOW = True
JOINS = {212: dict(kind='cut'), 470: dict(kind='dissolve'), 670: dict(kind='cut'), 830: dict(kind='dissolve')}


def on(f, f0, f1=None, d=9):
    """Levha: f0'da 9 karede yumuşakça büyür, f1'de kaybolur. Zıplama/overshoot yok."""
    if f1 is not None and f >= f1:
        return 0
    return ease((f - f0) / d)


# 1) Kanca: mutfak, çaydanlık; kaynar su dökülür (L1-L2)
S1 = shot('kit', **dolly((-.6, -3.4, 1.35), (-.6, 1.5, 1.7), 0, 212), lens=28,
          cards=[dict(id='A', x=-.8, y=.6, seed=.3,
                      pose=acted([(0, 'idle'), (60, 'explain'), (150, 'shock')]), talk=(0, 0))],
          vis=lambda f: dict(p_hook=on(f, 6)),
          fx=lambda f: dict(x=-1.3, y=1.9, z=1.3, items=burst('steam', f, 140, 600, 900, 260, 2)))

# 2) Anne diş macunu, komşu yoğurt; soru; CEVAP (L3-L5)
S2 = shot('kit', **push((0.0, -4.4, 1.55), (-.15, 1.5, 2.2), 212, 470, pct=.15), lens=26,
          cards=[dict(id='B', x=-1.15, y=.9, seed=1.1, pose=acting(212, 330, seed=3), talk=(218, 292)),
                 dict(id='A', x=-.1, y=.5, seed=.3, pose=acted([(212, 'slump'), (330, 'think'), (412, 'shock')])),
                 dict(id='C', x=.95, y=.9, seed=2.0, pose=acting(290, 330, seed=5), talk=(290, 326))],
          vis=lambda f: dict(p_macun=on(f, 250, 412), p_yogurt=on(f, 301, 412), p_soru=on(f, 330, 410), p_cevap=on(f, 412)))

# 3) Bilgi odası: diş macunu / yoğurt / buz yok (L6-L7)
S3 = shot('info', **dolly((60.1, -3.6, 1.5), (60.2, 1.5, 2.6), 470, 670, pct=.25), lens=26,
          cards=[dict(id='D', x=59.55, y=.6, seed=.7, pose=acting(470, 670, seed=7), talk=(470, 660))],
          vis=lambda f: dict(i1=on(f, 478), i2=on(f, 495), i3=on(f, 579)))

# 4) Lavabo: serin akan su, 10-20 dakika (L8-L9)
S4 = shot('kit', **dolly((.3, -3.3, 1.4), (.6, 1.6, 1.9), 670, 830, pct=.3), lens=28,
          cards=[dict(id='A', x=.25, y=.75, seed=.3, pose=acted([(670, 'explain'), (750, 'happy')]))],
          vis=lambda f: dict(water=on(f, 674, d=4), p_su=on(f, 676)))

# 5) Bilgi odası 2: yüzük/saat, su toplarsa, 112; kapanış çağrısı (L10-L13)
S5 = shot('info', **push((57.6, -3.8, 1.5), (57.5, 1.5, 2.7), 830, 1125, pct=.15), lens=26,
          cards=[dict(id='D', x=58.35, y=.6, seed=.7, pose=acted(list(acting(830, 1034, seed=9, poses=('explain', 'think'))) + [(1034, 'point_l')]), talk=(830, 1095)),
                 ],
          vis=lambda f: dict(j1=on(f, 831, 1032), j2=on(f, 907, 1032), j3=on(f, 949, 1032), j4=on(f, 1034)))

SHOTS = [(S1, 0, 212), (S2, 212, 470), (S3, 470, 670), (S4, 670, 830), (S5, 830, 1125)]
