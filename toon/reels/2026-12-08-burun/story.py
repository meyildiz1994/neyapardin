"""Burun kanaması Short (37 sn ses + 1 sn kuyruk). Sakin kurgu: 5 çekim, geçişler cut/dissolve, levhalar yumuşak açılır."""
from toon_story import *

LEN = 1140
SHADOW = True
JOINS = {227: dict(kind='cut'), 506: dict(kind='dissolve'), 717: dict(kind='cut'), 889: dict(kind='dissolve')}


def on(f, f0, f1=None, d=9):
    if f1 is not None and f >= f1:
        return 0
    return ease((f - f0) / d)


S1 = shot('din', **dolly((-.5, -3.4, 1.35), (-.4, 1.5, 1.7), 0, 227), lens=28,
          cards=[dict(id='A', x=-.5, y=.6, seed=.3, pose=acted([(0, 'idle'), (70, 'think'), (140, 'shock')]))],
          vis=lambda f: dict(p_hook=on(f, 6)))

S2 = shot('din', **push((0.0, -4.4, 1.55), (-.15, 1.5, 2.2), 227, 506, pct=.15), lens=26,
          cards=[dict(id='B', x=-1.15, y=.9, seed=1.1, pose=acting(227, 335, seed=3), talk=(227, 328)),
                 dict(id='A', x=-.1, y=.5, seed=.3, pose=acted([(227, 'slump'), (335, 'think'), (419, 'shock')])),
                 dict(id='C', x=.95, y=.9, seed=2.0, pose=acting(227, 335, seed=5), talk=(290, 328))],
          vis=lambda f: dict(p_geri=on(f, 293, 419), p_soru=on(f, 335, 417), p_cevap=on(f, 419)))

S3 = shot('info', **dolly((60.1, -3.6, 1.5), (60.2, 1.5, 2.6), 506, 717, pct=.25), lens=26,
          cards=[dict(id='D', x=59.55, y=.6, seed=.7, pose=acting(506, 717, seed=7), talk=(506, 704))],
          vis=lambda f: dict(i1=on(f, 506), i2=on(f, 569), i3=on(f, 630)))

S4 = shot('din', **dolly((.3, -3.3, 1.4), (.2, 1.6, 1.9), 717, 889, pct=.3), lens=28,
          cards=[dict(id='A', x=.15, y=.6, seed=.3, pose=acted([(717, 'lean_in'), (800, 'happy')]))],
          vis=lambda f: dict(p_sik=on(f, 717)))

S5 = shot('info', **push((57.6, -3.8, 1.5), (57.5, 1.5, 2.7), 889, 1140, pct=.15), lens=26,
          cards=[dict(id='D', x=58.35, y=.6, seed=.7,
                      pose=acted(list(acting(889, 1050, seed=9, poses=('explain', 'think'))) + [(1050, 'point_l')]), talk=(889, 1109))],
          vis=lambda f: dict(j1=on(f, 889, 1048), j2=on(f, 943, 1048), j3=on(f, 1000, 1048), j4=on(f, 1050)))

SHOTS = [(S1, 0, 227), (S2, 227, 506), (S3, 506, 717), (S4, 717, 889), (S5, 889, 1140)]
