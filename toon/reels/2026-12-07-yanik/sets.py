"""Yanık Short: mutfak (x=0) ve bilgi odası (x=60). Tüm levhalar HIDDEN, story yumuşakça açar (zıplama yok)."""
from toon_lib import *

SCENE = dict(sun_energy=3.0, world='#c8d4e4', world_strength=.6)

# ---- mutfak
room_set('kit', 0, floor=('#c9b79a', '#d6c6a8'), wall=('#f1ead8', '#f7f1e2'), wain=('#3f7f8c', '#4a909e'), trim='#e8c25a')
wood = painted('counter_m', '#8a5a36', '#9a6842', 1.5)
top = mat('counter_top', '#e9e4da', .4)
bx('counter', (3.2, .7, .9), (-.4, 2.05, .45), wood)
bx('counter_top', (3.3, .76, .06), (-.4, 2.05, .93), top)
steel = mat('steel', '#b9c0c8', .25, .9)
# çaydanlık (ocakta, solda)
cyl('kettle', .15, .28, (-1.3, 2.0, 1.1), mat('kettle_m', '#c0392b', .35), None, seg=24)
cyl('kettle_top', .1, .18, (-1.3, 2.0, 1.33), mat('kettle_m2', '#d35445', .35), None, seg=24)
cyl('stove', .22, .03, (-1.3, 2.0, .975), mat('stove_m', '#222428', .6), None, seg=24)
# lavabo ve musluk (sağda)
bx('sink', (.7, .5, .04), (.75, 2.0, .965), mat('sink_m', '#5d6670', .3, .6))
cyl('tap', .025, .45, (.75, 2.3, 1.18), steel, None, seg=12)
bx('tap_arm', (.05, .3, .05), (.75, 2.17, 1.38), steel)
cyl('water', .018, .38, (.75, 2.03, 1.17), mat('water_m', '#9fd8f5', .1, 0, 1.2), None, seg=12)

RED, WHITE, DARK, CREAM, GREEN = '#c0392b', '#ffffff', '#1b1f2a', '#f6ead0', '#1e8449'
plate('p_hook', 'HER YIL BİNLERCE\nYANIK', 0.46, (-.4, 2.5, 3.55), DARK, CREAM)
plate('p_macun', 'DİŞ MACUNU?', 0.34, (-1.25, 2.5, 3.0), CREAM, DARK)
plate('p_yogurt', 'YOĞURT?', 0.34, (.95, 2.5, 3.0), CREAM, DARK)
plate('p_soru', 'SEN OLSAN\nNE YAPARDIN?', 0.46, (-.15, 2.45, 4.0), DARK, CREAM)
plate('p_cevap', 'CEVAP: HİÇBİRİ', 0.55, (-.15, 2.4, 4.0), RED, WHITE)
plate('p_su', '10-20 DAKİKA\nSERİN AKAN SU', 0.42, (.75, 2.5, 3.6), GREEN, WHITE)

# ---- bilgi odası
room_set('info', 60, floor=('#b9c4cf', '#c7d1db'), wall=('#eef2f5', '#f6f8fa'), wain=('#2c4a6b', '#35587e'), trim='#e8c25a')
bx('brand_plate', (.72, .02, .72), (61.6, 2.57, 2.0), mat('brand_bg', '#101522', .5))
image_plane('brand', BRAND, .62, (61.6, 2.55, 2.0), lit=True)
plate('i1', 'DİŞ MACUNU SÜRME', 0.36, (60.75, 2.5, 4.3), RED, WHITE)
plate('i2', 'YOĞURT SÜRME', 0.36, (60.75, 2.5, 3.65), RED, WHITE)
plate('i3', 'BUZ KOYMA', 0.36, (60.75, 2.5, 3.0), RED, WHITE)
plate('j1', 'YÜZÜK, SAAT ÇIKAR', 0.32, (57.3, 2.5, 4.3), GREEN, WHITE)
plate('j2', 'SU TOPLARSA PATLATMA', 0.32, (57.3, 2.5, 3.65), DARK, CREAM)
plate('j3', 'BÜYÜK YANIKTA 112', 0.32, (57.3, 2.5, 3.0), RED, WHITE)
plate('j4', 'SEN NE YAPARDIN?\nYORUMLARA YAZ', 0.46, (57.3, 2.45, 3.7), RED, WHITE)

HIDDEN = ['p_hook', 'p_macun', 'p_yogurt', 'p_soru', 'p_cevap', 'p_su', 'water', 'i1', 'i2', 'i3', 'j1', 'j2', 'j3', 'j4']
FACE_CAM = []
