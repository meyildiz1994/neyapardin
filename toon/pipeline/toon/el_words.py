"""ElevenLabs kelime zamanlarini kitin voice_words.json bicimine cevirir (whisper gerekmez).
python el_words.py <reel> <el_words.json>
<el_words.json>: creative_get_flow_run_status yanitindaki `words` listesi ([{word|text, start, end}, ...]).
Satir (line) bilgisi <reel>/script.txt'ten gelir: her satir bir cumle. Altyazi script'teki yazimi kullanir."""
import json, re, sys
from pathlib import Path
R = Path(sys.argv[1])
raw = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig'))
raw = raw.get('words', raw) if isinstance(raw, dict) else raw
heard = [(str(w.get('word', w.get('text', ''))).strip(), float(w['start']), float(w['end'])) for w in raw]
heard = [h for h in heard if h[0] and re.search(r'\w', h[0])]
lines = [l.strip() for l in (R / 'script.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
script = [(w, n + 1) for n, l in enumerate(lines) for w in l.split()]
if len(script) != len(heard):
    print(f'UYARI: script {len(script)} kelime, ses {len(heard)} kelime; sirayla eslenip kalan kelimeler araya yayildi')
out = []
for i, (w, ln) in enumerate(script):
    j = min(len(heard) - 1, round(i * (len(heard) - 1) / max(1, len(script) - 1))) if len(script) != len(heard) else i
    out.append(dict(word=w, start=round(heard[j][1], 3), end=round(heard[j][2], 3), line=ln, i=i, interp=len(script) != len(heard)))
(R / 'voice_words.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('WORDS_OK', len(out), 'kelime,', round(out[-1]['end'], 2), 's,', int(out[-1]['end'] * 30) + 1, 'kare')
