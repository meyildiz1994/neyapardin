"""Uzun video u02 (deprem, enkaz altında 72 saat). Yatay 16:9 (TOON_ASPECT=h).
Setler: oda (x=0, gece yatak odası), sehir (x=60, gece sokak + Çiçek Apartmanı), enkaz (x=-60, enkaz altındaki boşluk),
dis (x=120, gündüz enkaz yığını + kurtarma ekibi). Kamera hep -Y tarafında, +Y'ye bakar. Levhalar HIDDEN, story'de vis ile açılır."""
from toon_sets import *
from toon_props import *

SCENE = dict(sun_energy=2.6, world='#c9d3e6', world_strength=.65)

RED, WHITE, DARK, CREAM, GREEN, YEL = '#c0392b', '#ffffff', '#1b1f2a', '#f6ead0', '#1e8449', '#f2c230'
P = dict(pad=(.22, .12))

# ------------------------------------------------------------------ ODA (x=0): gece yatak odası
g = group('oda', None, (0, 0, 0))
p = 'oda_'
bx(p + 'floor', (14, 12, .1), (0, -2, -.05), painted(p + 'fl', '#8a5a3c', '#946446', .4), g)
wall = painted(p + 'wall', '#5d6e9c', '#6a7aa8', .4)
bx(p + 'back', (14, .2, 5), (0, 3.2, 2.5), wall, g)
bx(p + 'left', (.2, 10, 5), (-4.2, -1.5, 2.5), wall, g)
bx(p + 'right', (.2, 10, 5), (4.2, -1.5, 2.5), wall, g)
bx(p + 'base', (14, .25, .15), (0, 3.06, .07), mat(p + 'basem', '#e9e2d0', .6), g)
# pencere: gece şehri
bx(p + 'win', (2.2, .05, 1.5), (-1.4, 3.08, 2.1), flat(p + 'winm', '#16224a'), g)
for i, (wx, wz, wh) in enumerate(((-2.2, 1.6, .9), (-1.75, 1.5, 1.1), (-1.15, 1.55, .7), (-.6, 1.45, 1.0))):
    bx(f'{p}twr{i}', (.45, .03, wh), (wx, 3.05, wz + wh / 2 - .1), flat(p + 'twrm', '#0d1530'), g)
    for j in range(3):
        bx(f'{p}tl{i}{j}', (.07, .02, .07), (wx - .1 + (j % 2) * .18, 3.03, wz + .1 + j * .22), mat(p + 'tlm', '#ffd27a', glow=2.0), g)
bx(p + 'moon', (.22, .02, .22), (-.6, 3.04, 2.6), mat(p + 'moonm', '#fff4cf', glow=2.5), g)
for sx, sz in ((0, .8), (0, -.8)):
    pass
bx(p + 'wf_t', (2.4, .12, .1), (-1.4, 3.02, 2.9), mat(p + 'wfm', '#e9e2d0', .5), g)
bx(p + 'wf_b', (2.4, .16, .1), (-1.4, 3.0, 1.32), mat(p + 'wfm', '#e9e2d0', .5), g)
bx(p + 'wf_m', (.08, .1, 1.5), (-1.4, 3.02, 2.1), mat(p + 'wfm', '#e9e2d0', .5), g)
# kapı
bx(p + 'door', (1.0, .08, 2.2), (-3.2, 3.08, 1.1), painted(p + 'doorm', '#7a4a2a', '#84522f', .5), g)
cyl(p + 'knob', .05, .06, (-2.8, 3.0, 1.05), mat(p + 'knobm', '#d8b04a', .3, .8), g, rot=(math.radians(90), 0, 0))
# yatak
bx(p + 'bed', (2.2, 1.6, .42), (1.4, 2.0, .3), painted(p + 'bedm', '#6b3a1e', '#7c4526', .6), g)
bx(p + 'sheet', (2.15, 1.55, .14), (1.4, 2.0, .58), painted(p + 'sheetm', '#f2efe6', '#e8e4d8', .5), g)
bx(p + 'blanket', (2.17, 1.0, .16), (1.4, 1.7, .6), painted(p + 'blankm', '#c0392b', '#cc4436', .5), g)
bx(p + 'head', (2.3, .12, 1.1), (1.4, 2.82, .55), painted(p + 'headm', '#6b3a1e', '#7c4526', .6), g)
bx('pillow', (.7, .4, .16), (1.0, 2.5, .72), mat(p + 'pilm', '#ffffff', .7), g, bevel=.05)
# komodin, su şişesi (özet için düdük ve fener HIDDEN)
bx(p + 'stand', (.6, .5, .6), (-.1, 2.6, .3), painted(p + 'standm', '#7a4a2a', '#84522f', .5), g)
cyl('bottle', .07, .32, (-.2, 2.55, .76), mat(p + 'botm', '#7fd0ff', .2), g)
cyl(p + 'cap', .04, .05, (-.2, 2.55, .95), mat(p + 'capm', '#1e5fbf', .5), g)
cyl('whistle', .045, .14, (0.05, 2.5, .65), mat(p + 'whm', '#f2c230', .4), g, rot=(0, math.radians(90), 0))
cyl('torch', .05, .26, (.1, 2.7, .66), mat(p + 'tom', '#2b2f3a', .5), g, rot=(0, math.radians(90), 0))
# duvardaki tablo (sarsıntıda düşer: objs ile)
tg = group('tablo', g, (2.6, 3.05, 2.2))
bx('tablo_f', (.8, .05, .6), (0, 0, 0), mat(p + 'tfm', '#d8b04a', .5), tg)
bx('tablo_i', (.66, .03, .46), (0, -.02, 0), flat(p + 'tim', '#3f8f6f'), tg)
lamp(g, p, (1.0, 1.0, 3.6), energy=350, hex='#c9d6ff', size=1.5)
lamp(g, p, (-.1, 2.3, 1.4), energy=60, hex='#ffcf8a', size=.3)

# ------------------------------------------------------------------ SEHİR (x=60): gece sokak, Çiçek Apartmanı
street_set('sehir', 60, sky_top='#14204a', sky_hor='#3d4f86', road='#262b3d', pave='#8f8a96')
ag = group('apt', None, (60, 13.0, 0))
bx('apt_body', (7, 5, 15), (0, 0, 7.5), win_mat('apt_wm', '#c9b79a', '#b8a586', '#1c2a4a', '#ffd27a', sx=1.4, sz=1.8, frac=.15, glow=1.5, seed=2.0), ag)
plate('apt_sign', 'ÇİÇEK APT.', .5, (0, -2.6, 3.2), CREAM, DARK, parent=ag)

# ------------------------------------------------------------------ ENKAZ (x=-60): enkaz altındaki boşluk
eg = group('enkaz', None, (-60, 0, 0))
p = 'enk_'
conc = painted(p + 'conc', '#9a9086', '#a59a8f', .5)
conc2 = painted(p + 'conc2', '#7d746b', '#877d73', .5)
dust = painted(p + 'dust', '#b9ab98', '#c4b6a2', .5)
box(eg, p, 'floor', (12, 10, .2), (0, 1, -.1), dust)
box(eg, p, 'back', (12, .4, 4), (0, 4.0, 1.6), conc2, rot=(-8, 0, 0))
box(eg, p, 'slabL', (4, 3, .3), (-2.6, 2.0, 1.2), conc, rot=(0, 28, 0))
box(eg, p, 'slabR', (4, 3, .3), (2.8, 2.2, 1.4), conc, rot=(0, -24, 0))
box(eg, p, 'roof', (7, 5, .35), (0, 1.8, 2.75), conc2, rot=(0, 4, 0))
box(eg, p, 'beam', (6, .35, .4), (0, .6, 2.15), painted(p + 'beamm', '#8c8279', '#958a80', .5), rot=(0, 3, 0))
for i, (x, y, s) in enumerate(((-1.6, 2.6, .5), (1.4, 2.9, .6), (-.6, 3.1, .45), (2.1, 1.7, .4), (-2.2, 1.2, .5))):
    box(eg, p, f'rub{i}', (s, s * .8, s * .6), (x, y, s * .3), conc, rot=(0, 0, i * 23))
# boru (Mert'in vurduğu)
cy(eg, p, 'pipe', .07, 4, (.9, 1.7, .35), mat(p + 'pipem', '#b8bcc4', .3, .8), rot=(0, 90, 0))
# önde Mert'in alt gövdesini saklayan beton parçası
box(eg, p, 'front', (3.2, .5, .5), (0, .45, .25), conc)
cyl('enk_bottle', .07, .3, (-60 + .85, .75, .15), mat('enk_botm', '#7fd0ff', .2), None, rot=(0, math.radians(80), 0))
# telefon (yerde, ekranı parlar)
phone_g = group('enk_phone', eg, (.45, .5, .53))
bx('enk_phone_body', (.12, .2, .015), (0, 0, 0), mat(p + 'phb', '#20242c', .4), phone_g)
bx('enk_phone_scr', (.1, .17, .004), (0, 0, .01), mat(p + 'phs', '#cfe6ff', glow=3.0), phone_g)
lamp(eg, p, (0, -.5, 1.6), energy=260, hex='#ffe2b0', size=1.2)
lamp(eg, p, (.5, .3, .9), energy=90, hex='#d8ecff', size=.4)
# ışık huzmesi (kurtarma anı) HIDDEN
sunbeam('enk_beam', (-60 + .3, 1.5, 2.2), w=1.0, h=4.0, rot=-15, alpha=.35)
# SMS ekranı (insert): telefonu boy boy göster, setin arkasında, başka çekimlerin görmediği yerde
sg = group('smsg', None, (-60 + 4.5, -6.0, 1.45))
bx('sms_body', (.9, .06, 1.7), (0, .04, 0), mat('sms_bm', '#20242c', .4), sg, bevel=.06)
bx('sms_scr', (.8, .02, 1.5), (0, 0, 0), mat('sms_sm', '#e9f2fb', glow=.6), sg)
plate('sms_top', 'ANNE', .09, (0, -.03, .62), '#3b6fd6', WHITE, pad=(.3, .04), parent=sg)
plate('sms_msg', 'Enkaz altındayım.\nYaşıyorum.\nBina: Çiçek Apt.\n4. kat, arka taraf', .075, (.05, -.03, .1), '#2f9e5a', WHITE, pad=(.06, .05), parent=sg)
plate('sms_ok', 'Gönderiliyor...', .05, (.2, -.03, -.35), '#e9f2fb', '#5a6270', pad=(.02, .02), parent=sg)

# ------------------------------------------------------------------ DIŞ (x=120): gündüz enkaz yığını, kurtarma
street_set('dis', 120, sky_top='#6fa8dc', sky_hor='#f3e2c6')
dg = group('yigin', None, (120, 0, 0))
p = 'dis_'
rn = random.Random(7)
for i in range(26):
    s = rn.uniform(.8, 2.2)
    box(dg, p, f'pile{i}', (s * 1.6, s, s * .35), (rn.uniform(-4.5, 4.5), rn.uniform(2.5, 6.5), rn.uniform(.1, 1.8)), conc if i % 2 else conc2,
        rot=(rn.uniform(-25, 25), rn.uniform(-30, 30), rn.uniform(0, 90)))
box(dg, p, 'stump', (5, 3, 3.5), (2.5, 8.5, 1.75), conc2)
cy(dg, p, 'pole', .06, 4.5, (-3.2, 1.2, 2.25), mat(p + 'polem', '#3a3f4a', .5, .5))
bx('dis_flood', (.6, .25, .4), (-3.2 + 120, 1.1, 4.4), mat(p + 'flm', '#fff8dc', glow=4.0))
van('amb', (120 + 4.6, -1.2, 0), hex='#f4f4f4')
plate('amb_sign', 'AMBULANS', .28, (120 + 4.6, -2.25, 1.3), RED, WHITE)
crowd('dis_crowd', 120 - 9, 120 + 9, 10, 13, 18, seed=3)

# ------------------------------------------------------------------ LEVHALAR (HIDDEN)
TITLES = {
    't0': ('SAAT 04:17', 60, (60, 3.0, 3.4)),
    't1': ('İLK 10 SANİYE', 0, (0.4, 2.9, 3.4)),
    't2': ('SARSINTI BİTTİ', -60, (-60, 2.6, 1.85)),
    't3': ('1. SAAT', -60, (-60, 2.6, 1.85)),
    't4': ('3. SAAT', -60, (-60, 2.6, 1.85)),
    't5': ('12. SAAT', -60, (-60, 2.6, 1.85)),
    't6': ('24. SAAT', -60, (-60, 2.6, 1.85)),
    't7': ('48. SAAT', -60, (-60, 2.6, 1.85)),
    't8': ('72. SAAT', 120, (120, 2.0, 3.6)),
    't9': ('ÖZET', 0, (0.4, 2.9, 3.4)),
}
for k, (body, ox, loc) in TITLES.items():
    plate(k, body, .55, loc, YEL, DARK, **P)

def qa(name, body, loc, bg, fg, size=.32):
    plate(name, body, size, loc, bg, fg, **P)

# soru levhaları (her sette)
qa('q_oda', 'SEN NE YAPARDIN?', (0.4, 2.9, 3.0), DARK, CREAM, .4)
qa('q_enk', 'SEN NE YAPARDIN?', (-60, 2.6, 1.8), DARK, CREAM, .3)
# cevaplar
qa('a1', 'KOŞMA!\nÇÖK - KAPAN - TUTUN', (0.4, 2.9, 3.1), RED, WHITE, .3)
qa('a2', 'ASLA ATEŞ YAKMA!', (-60, 2.6, 1.8), RED, WHITE, .26)
qa('a3', 'BAĞIRMA:\nBORUYA 3 KEZ VUR', (-60, 2.6, 1.8), RED, WHITE, .22)
qa('a4', 'ARAMA DEĞİL,\nMESAJ AT', (-60, 2.6, 1.8), RED, WHITE, .24)
qa('a5', 'SUYU TAKSİM ET', (-60, 2.6, 1.8), GREEN, WHITE, .26)
qa('a6', 'NEFES: 4 AL, 4 TUT, 4 VER', (-60, 2.6, 1.8), GREEN, WHITE, .2)
qa('a7', 'ŞİMDİ SES VER!', (-60, 2.6, 1.8), RED, WHITE, .26)
qa('a8', 'ACELE ETME:\nEZİLME SENDROMU', (-60, 2.6, 1.8), RED, WHITE, .22)
qa('i_gaz', 'GAZ KOKUSU', (-60 - 1.2, 2.6, 1.8), DARK, CREAM, .2)
qa('i_pil31', 'PİL %31', (-60 + 1.3, 2.6, 1.8), DARK, CREAM, .2)
qa('i_pil9', 'PİL %9', (-60 + 1.3, 2.6, 1.8), RED, WHITE, .2)
qa('i_kopek', 'ARAMA KÖPEĞİ SENİ BULDU', (-60, 2.6, 1.8), GREEN, WHITE, .2)
qa('i_ses', '"SESİMİ DUYAN VAR MI?"', (-60, 2.6, 1.8), DARK, CREAM, .2)
qa('i_sessiz', 'SESSİZLİK ANI', (-60, 2.6, 1.8), DARK, CREAM, .22)
# özet listesi (oda)
for i, l in enumerate(('1. ÇÖK - KAPAN - TUTUN', '2. ATEŞ YAKMA', '3. BAĞIRMA, BORUYA VUR', '4. ARAMA DEĞİL MESAJ', '5. SUYU TAKSİM ET', '6. ACELE ETME')):
    plate(f'r{i}', l, .22, (-1.7 + (i % 2) * 3.6, 2.95, 4.3 - (i // 2) * .5), CREAM, DARK, pad=(.12, .06))
qa('cta', 'SEN HANGİSİNİ YANLIŞ YAPARDIN?\nYORUMLARA YAZ', (0.4, 2.85, 2.55), RED, WHITE, .26)

HIDDEN = list(TITLES) + ['q_oda', 'q_enk', 'a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'i_gaz', 'i_pil31', 'i_pil9', 'i_kopek', 'i_ses', 'i_sessiz',
                         'r0', 'r1', 'r2', 'r3', 'r4', 'r5', 'cta', 'whistle', 'torch', 'enk_beam']
FACE_CAM = []
