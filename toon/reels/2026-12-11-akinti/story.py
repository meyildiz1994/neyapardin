"""Akıntı Short (46 sn): kısa film kurgusu, 2-4 sn'lik çekimler, sürekli kanca. Geçişler yalnız cut. Mert = A (suda z<0: yalnız baş-omuz görünür)."""
from toon_story import *

LEN = 1420
SHADOW = True


def on(f, f0, f1=None, d=6):
    if f1 is not None and f >= f1:
        return 0
    return ease((f - f0) / d)


SW = -.75      # yüzerken kart yüksekliği (baş-omuz su üstünde)
# plaj: kamera kumda, denize bakar
S1 = shot('beach', **push((-.6, -4.0, 1.4), (.3, 6, 1.0), 0, 50, pct=.25), lens=28,
          cards=[dict(id='A', x=.6, y=3.6, z=-.7, seed=.3, pose='happy')])
# deniz: kamera suda, kıyıya bakar; ikisi birlikte açığa kayar -> kıyı uzaklaşır
S2 = shot('sea', cam=[(50, (60.3, -1.0, .55)), (120, (60.3, -5.0, .55))], tgt=[(50, (60, 6, .3)), (120, (60, 2, .3))], lens=30,
          cards=[dict(id='A', x=60, y=[(50, 2.2), (120, -1.8)], z=SW, seed=.3, pose='idle')],
          vis=lambda f: dict(p_hook=0))
S2b = shot('beach', **push((0, -3.0, 2.2), (1.0, 12, .5), 75, 120, pct=.1), lens=32,
           cards=[dict(id='A', x=1.0, y=[(75, 8), (120, 11)], z=SW, seed=.3, pose='shock')],
           vis=lambda f: dict(p_hook=on(f, 76)))
S3 = shot('sea', **push((60.2, -2.2, .5), (60, 1.5, .6), 120, 175, pct=.3), lens=40,
          cards=[dict(id='A', x=60, y=1.5, z=[(120, SW), (175, SW - .15)], seed=.3, pose='shock')])
S4 = shot('beach', **push((-1.5, -6, 7.5), (1.0, 12, 0), 175, 233, pct=.12), lens=24,
          cards=[dict(id='A', x=1.0, y=[(175, 12), (233, 14)], z=SW, seed=.3, pose='shock')])
S5 = shot('beach', **push((-1.2, -3.0, 1.5), (-.6, 1, 1.6), 233, 290, pct=.3), lens=30,
          cards=[dict(id='B', x=-.9, y=.3, seed=1.1, pose='point_r', talk=(233, 290)),
                 dict(id='C', x=.4, y=.8, seed=2.0, pose='shock')])
S6 = shot('beach', **push((.2, -2.8, 1.5), (.5, 3, 2.2), 290, 360, pct=.2), lens=28,
          cards=[dict(id='C', x=.3, y=.6, seed=2.0, pose=acted([(290, 'point_r'), (320, 'cheer')]), talk=(290, 350))],
          vis=lambda f: dict(p_bag=on(f, 318)))
S7 = shot('sea', **push((60.1, -2.6, .5), (60, 1.5, .5), 360, 450, pct=.25), lens=36,
          cards=[dict(id='A', x=60, y=1.5, z=SW, seed=.3, pose=acted([(360, 'reach'), (380, 'grit'), (400, 'reach'), (420, 'grit')]))])
S8 = shot('sea', **pull((60.0, -3.0, .9), (60, 4, .9), 450, 500, pct=.2), lens=26,
          cards=[dict(id='A', x=60, y=1.5, z=SW, seed=.3, pose=acted([(450, 'grit'), (470, 'reach')]))],
          vis=lambda f: dict(q_kip=on(f, 452)))
S9 = shot('sea', **push((60.15, -2.0, .45), (60, 1.5, .55), 500, 610, pct=.3), lens=42,
          cards=[dict(id='A', x=60, y=1.5, z=[(500, SW), (610, SW - .25)], seed=.3, pose=acted([(500, 'slump'), (540, 'defeat')]))])
S10 = shot('sea', **push((60.0, -2.4, .9), (60, 6, 1.7), 610, 683, pct=.1), lens=30,
           cards=[dict(id='A', x=60, y=1.5, z=SW - .25, seed=.3, pose='defeat')],
           vis=lambda f: dict(p_soru=on(f, 614)))
S11 = shot('sea', **push((60.0, -2.4, .9), (60, 6, 1.7), 683, 750, pct=.15), lens=30,
           cards=[dict(id='A', x=60, y=1.5, z=SW - .25, seed=.3, pose='shock')],
           vis=lambda f: dict(p_cevap=on(f, 683)))
S12 = shot('beach', **push((-1.5, -6, 7.5), (1.0, 13, 0), 750, 940, pct=.15), lens=24,
           cards=[dict(id='A', x=1.0, y=14, z=SW, seed=.3, pose='grit')],
           vis=lambda f: dict(i1=on(f, 753), i2=on(f, 886)))
S13 = shot('sea', cam=[(940, (60.0, -3.4, .7)), (1030, (62.0, -3.4, .7))], tgt=[(940, (60, 4, .8)), (1030, (62, 4, .8))], lens=28,
           cards=[dict(id='A', x=[(940, 60), (1030, 62.4)], y=1.5, z=SW - .1, seed=.3, pose=acted([(940, 'reach'), (970, 'explain'), (1000, 'reach')]))],
           vis=lambda f: dict(i3=on(f, 943)))
S14 = shot('sea', **push((62.3, -3.0, .7), (62.4, 4, 1.4), 1030, 1150, pct=.15), lens=28,
           cards=[dict(id='A', x=62.4, y=1.5, z=SW - .1, seed=.3, pose=acted([(1030, 'idle'), (1080, 'cheer')]))],
           vis=lambda f: dict(i4=on(f, 1035)))
S15 = shot('beach', **push((-1.5, -6, 7.5), (2.5, 10, 0), 1150, 1225, pct=.15), lens=24,
           cards=[dict(id='A', x=[(1150, 4.5), (1225, 4.0)], y=[(1150, 9), (1225, 5.5)], z=SW, seed=.3, pose='reach')],
           vis=lambda f: dict(i5=on(f, 1155)))
S16 = shot('beach', **push((.4, -3.4, 1.5), (.6, 2, 1.7), 1225, 1320, pct=.3), lens=28,
           cards=[dict(id='B', x=-.7, y=.8, seed=1.1, pose='happy'),
                  dict(id='A', x=.5, y=.4, seed=.3, pose=acted([(1225, 'slump'), (1270, 'cheer')])),
                  dict(id='C', x=1.6, y=.9, seed=2.0, pose='happy')])
S17 = shot('beach', **push((0, -3.6, 1.6), (0, 4, 2.4), 1320, 1420, pct=.12), lens=28,
           cards=[dict(id='A', x=-.4, y=.4, seed=.3, pose='point_r')],
           vis=lambda f: dict(j4=on(f, 1321)))

SHOTS = [(S1, 0, 50), (S2, 50, 75), (S2b, 75, 120), (S3, 120, 175), (S4, 175, 233), (S5, 233, 290), (S6, 290, 360), (S7, 360, 450),
         (S8, 450, 500), (S9, 500, 610), (S10, 610, 683), (S11, 683, 750), (S12, 750, 940), (S13, 940, 1030), (S14, 1030, 1150),
         (S15, 1150, 1225), (S16, 1225, 1320), (S17, 1320, 1420)]
JOINS = {b: dict(kind='cut') for _, _, b in SHOTS[:-1]}
