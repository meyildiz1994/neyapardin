"""Burun kanaması Short: yemek odası (x=0) ve bilgi odası (x=60). Levhalar HIDDEN, story yumuşakça açar."""
from toon_lib import *

SCENE = dict(sun_energy=3.0, world='#c8d4e4', world_strength=.6)

room_set('din', 0, floor=('#b98a5e', '#c69a6c'), wall=('#f3ead6', '#f8f1e0'), wain=('#7a3e3e', '#8c4a48'), trim='#e8c25a')
wood = painted('table_m', '#6b3a1e', '#7c4526', 1.5)
bx('table', (2.6, .9, .06), (-.1, 1.6, .78), wood)
for sx in (-1, 1):
    bx(f'tleg{sx}', (.08, .8, .75), (-.1 + sx * 1.2, 1.6, .375), mat('tleg', '#5a2f18', .6))
plate_m = mat('dish', '#f4f4f0', .3)
for i, x in enumerate((-.9, -.1, .7)):
    cyl(f'dish{i}', .16, .02, (x, 1.5, .82), plate_m, None, seg=24)
cyl('soup', .13, .025, (-.1, 1.5, .83), mat('soup_m', '#d9862f', .4), None, seg=24)

RED, WHITE, DARK, CREAM, GREEN = '#c0392b', '#ffffff', '#1b1f2a', '#f6ead0', '#1e8449'
plate('p_hook', 'HERKES BUNU\nYANLIŞ YAPIYOR', .44, (-.2, 2.5, 3.6), DARK, CREAM)
plate('p_geri', 'BAŞINI GERİYE AT!', .36, (-.15, 2.5, 3.05), CREAM, DARK)
plate('p_soru', 'SEN OLSAN\nNE YAPARDIN?', .46, (-.15, 2.45, 4.05), DARK, CREAM)
plate('p_cevap', 'CEVAP: GERİYE ATMA!', .48, (-.15, 2.4, 4.05), RED, WHITE)
plate('p_sik', 'ÖNE EĞİL\nYUMUŞAK KISMI SIKIŞTIR\n10 DAKİKA', .36, (.2, 2.5, 3.7), GREEN, WHITE)

room_set('info', 60, floor=('#b9c4cf', '#c7d1db'), wall=('#eef2f5', '#f6f8fa'), wain=('#2c4a6b', '#35587e'), trim='#e8c25a')
bx('brand_plate', (.72, .02, .72), (61.6, 2.57, 2.0), mat('brand_bg', '#101522', .5))
image_plane('brand', BRAND, .62, (61.6, 2.55, 2.0), lit=True)
plate('i1', 'KAN BOĞAZA AKAR', .36, (60.75, 2.5, 4.3), RED, WHITE)
plate('i2', 'MİDE BULANIR', .36, (60.75, 2.5, 3.65), RED, WHITE)
plate('i3', 'DİK OTUR, ÖNE EĞİL', .34, (60.75, 2.5, 3.0), GREEN, WHITE)
plate('j1', '15 DAKİKADA DURMAZSA', .3, (57.3, 2.5, 4.3), DARK, CREAM)
plate('j2', 'BAŞINA DARBE ALDIYSAN', .3, (57.3, 2.5, 3.65), DARK, CREAM)
plate('j3', 'ACİLE GİT: 112', .34, (57.3, 2.5, 3.0), RED, WHITE)
plate('j4', 'SEN NE YAPARDIN?\nYORUMLARA YAZ', .46, (57.3, 2.45, 3.7), RED, WHITE)

HIDDEN = ['p_hook', 'p_geri', 'p_soru', 'p_cevap', 'p_sik', 'i1', 'i2', 'i3', 'j1', 'j2', 'j3', 'j4']
FACE_CAM = []
