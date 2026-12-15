"""Akıntı Short: plaj (x=0, kamera kumda, denize bakar) ve deniz (x=60, kamera suda, kıyıya bakar). Levhalar HIDDEN."""
from toon_sets import *

SCENE = dict(sun_energy=3.2, world='#cfe3f2', world_strength=.7)
SEA, SEA2, SAND, FOAM, RIP = '#2a8fc4', '#3aa6d6', '#e8cf98', '#f4fbff', '#1d5d78'


def umbrella(n, x, y, col, z0=0.1):
    cyl(n + '_p', .03, 2.0, (x, y, z0 + 1.0), mat('pole', '#f2f2f2', .5), None, seg=8)
    cyl(n + '_t', 1.0, .08, (x, y, z0 + 2.0), mat(n + '_m', col, .6), None, seg=24)


# ---- PLAJ (x=0): kum y<2, deniz y>2, akıntı kanalı x=-.5..2.5 arası koyu şerit, dalga çizgileri kanalda kesik
sky('bsky', 0, '#3d8fd6', '#ffe6c2')
clouds('bcl', 0, n=5, seed=4)
bx('b_sea', (60, 60, .1), (0, 30, -.05), mat('b_sea_m', SEA, .25))
bx('b_rip', (3.0, 25.5, .02), (1.0, 15.2, .01), mat('b_rip_m', RIP, .4))
bx('b_sand', (60, 16, .3), (0, -6, 0.0), painted('b_sand_m', SAND, '#f0dcae', .4, tex=None))
bx('b_foam', (60, .35, .04), (0, 2.1, .02), mat('foam', FOAM, .5))
for k, yy in enumerate((5.5, 9.0, 13.0, 18.0)):
    bx(f'b_wl{k}', (25, .18, .03), (-13.0, yy, .02), mat('foam', FOAM, .5))
    bx(f'b_wr{k}', (25, .18, .03), (15.0, yy, .02), mat('foam', FOAM, .5))
for i, (x, y, c) in enumerate(((-4.5, -1.5, '#e74c3c'), (4.8, -2.0, '#f1c40f'), (-8, -3, '#3498db'), (8.5, -1.2, '#e67e22'))):
    umbrella(f'b_u{i}', x, y, c, .15)
cyl('b_flagpole', .04, 3.2, (-2.6, .6, 1.75), mat('pole', '#f2f2f2', .5), None, seg=8)
bx('b_flag', (.7, .02, .45), (-2.25, .6, 3.1), mat('flag_red', '#d62d20', .6))

# ---- DENİZ (x=60): kamera suda, kıyı y=30'da
sky('ssky', 60, '#3d8fd6', '#ffe6c2')
clouds('scl', 60, n=5, seed=7)
bx('s_sea', (60, 70, .1), (60, 0, -.05), mat('s_sea_m', SEA2, .25))
bx('s_sand', (60, 12, .4), (60, 31, .05), painted('s_sand_m', SAND, '#f0dcae', .4, tex=None))
bx('s_foam', (60, .5, .05), (60, 24.9, .02), mat('foam', FOAM, .5))
for i, (x, c) in enumerate(((54, '#e74c3c'), (58.5, '#f1c40f'), (63, '#3498db'), (67, '#e67e22'))):
    umbrella(f's_u{i}', x, 28.5 + (i % 2), c, .25)
for k, yy in enumerate((4, 9, 15, 20)):
    bx(f's_w{k}', (60, .15, .03), (60, yy, .02), mat('foam', FOAM, .5))

RED, WHITE, DARK, CREAM, GREEN = '#c0392b', '#ffffff', '#1b1f2a', '#f6ead0', '#1e8449'
# plaj levhaları (kamera -Y'den bakar)
plate('p_hook', 'KIYI UZAKLAŞIYOR!', .5, (0, 9, 4.2), DARK, CREAM)
plate('p_bag', 'KIYIYA YÜZ!', .55, (0, 7, 3.6), CREAM, DARK)
plate('i1', 'ÇEKEN AKINTI', 1.3, (1.0, 16, 5.6), RED, WHITE)
plate('i2', 'DAR BİR ŞERİT', 1.1, (1.0, 16, 3.4), DARK, CREAM)
plate('i5', 'ÇAPRAZ DÖN', 1.1, (3.5, 12, 4.6), GREEN, WHITE)
plate('j4', 'SEN NE YAPARDIN?\nYORUMLARA YAZ', .5, (0, 7, 3.9), RED, WHITE)
# deniz levhaları (kamera +Y'ye bakar; levhalar -Y'ye dönük, yani kameraya)
plate('q_kip', 'YERİNDEN KIPIRDAMIYOR', .42, (60, 6, 2.6), DARK, CREAM)
plate('p_soru', 'SEN OLSAN\nNE YAPARDIN?', .55, (60, 6, 2.6), DARK, CREAM)
plate('p_cevap', 'CEVAP:\nKIYIYA DOĞRU YÜZME!', .55, (60, 6, 2.6), RED, WHITE)
plate('i3', 'KIYIYA PARALEL YÜZ →', .5, (61.8, 6, 2.6), GREEN, WHITE)
plate('i4', 'SIRTÜSTÜ SÜZÜL\nEL SALLA', .5, (62.4, 6, 2.6), GREEN, WHITE)

HIDDEN = ['p_hook', 'p_bag', 'i1', 'i2', 'i5', 'j4', 'q_kip', 'p_soru', 'p_cevap', 'i3', 'i4']
FACE_CAM = []
