"""Kapak (thumbnail) üretir: render karesi + Anton ile büyük yazı.
python toon_kapak.py <kare.png> <cikti.jpg> "SATIR1\nSATIR2" [--renk sari|kirmizi|beyaz] [--yer ust|alt] [--boyut WxH]
Dikey (Short) için 1080x1920, yatay (uzun video) için --boyut 1280x720."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

a = sys.argv[1:]
src, out, text = a[0], a[1], a[2].replace('\\n', '\n')
def opt(k, d):
    return a[a.index(k) + 1] if k in a else d
RENK = dict(sari=(255, 214, 10), kirmizi=(235, 45, 35), beyaz=(255, 255, 255))[opt('--renk', 'sari')]
YER = opt('--yer', 'ust')
W, H = map(int, opt('--boyut', '1080x1920').split('x'))
FONT = Path(__file__).resolve().parents[2] / 'assets' / 'brand' / 'fonts' / 'Anton-Regular.ttf'

im = Image.open(src).convert('RGB')
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
x0, y0 = (im.width - W) // 2, (im.height - H) // 2
im = im.crop((x0, y0, x0 + W, y0 + H))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.1)
d = ImageDraw.Draw(im)
lines = text.split('\n')
size = int(min(W, H) * (0.19 if W < H else 0.17))
fnt = ImageFont.truetype(str(FONT), size)
while max(d.textlength(l, font=fnt) for l in lines) > W * .92:
    size -= 4
    fnt = ImageFont.truetype(str(FONT), size)
lh = size * 1.05
total = lh * len(lines)
top = H * (.08 if YER == 'ust' else .92) - (0 if YER == 'ust' else total)
for i, l in enumerate(lines):
    col = RENK if i == len(lines) - 1 else (255, 255, 255)
    d.text((W / 2, top + i * lh), l, font=fnt, fill=col, anchor='ma', stroke_width=max(6, size // 9), stroke_fill=(10, 10, 15))
im.save(out, quality=92)
print('KAPAK_OK', out, im.size)
