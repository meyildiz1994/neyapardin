# 'Ne yapardın?' haftalık UZUN video: json -> 1920x1080 mp4 + YouTube bölüm listesi
# Haftanın Short'larını bölüm olarak toplar, her birine "derin" kısım ekler (yanlış nereden çıktı, adım adım ne yapılır, kaynak).
# Short'un kendi sesi (ses/NN.mp3) yeniden kullanılır; ElevenLabs'e yalnızca yeni anlatım (giriş + derin + kapanış) gider.
#
# Kullanım (JSON'un klasöründen; workdir mutlak yol):
#   python3 ../araclar/ny_uzun.py u01.json /mutlak/workdir --metin            # ElevenLabs'e gidecek metni ve kredi tahminini yazar
#   python3 ../araclar/ny_uzun.py u01.json /mutlak/workdir /mutlak/cikti.mp4   # render (+ cikti.bolumler.txt)
#   seçenekler: --onizleme (yeni anlatım sesi yoksa sessiz, tahmini süreyle render), --bolum 1 (yalnızca giriş + 1. bölüm),
#               --is 4 (paralel tarayıcı), --fps 30
#
# JSON:
#  { "id", "baslik", "giris": [beat...], "bolumler": [bolum...], "kapanis": [beat...] }
#  bolum: { "ad": "Asansör düşüyor", "kaynak": "AFAD",
#           "short": "01_asansor.json", "short_ses": "ses/01.mp3",   # Short'tan gelen soru-cevap (sondaki "Yorumlara yaz" beat'i atlanır)
#           "beats": [...], "reveal": 3,                              # Short yoksa soru-cevap beat'leri burada (yeni anlatım)
#           "derin": [beat...] }                                     # yeni anlatım
#  beat alanları ny_short.py ile aynı (say, show, red, cap, big, img) + uzun videoya özel:
#    "adimlar": ["...", "..."]  numaralı liste (sırayla belirir), "sure": 2.5 (sessiz beat, say yok)
# Ses: yeni anlatımı ElevenLabs'te --metin çıktısıyla TEK seferde üret, split.py ile workdir/yeni/ içine böl.
#      Short sesleri workdir/sNN/ içine bölünür: Short JSON'undaki "baslar" (split.py'ye verilen başlangıçlar) varsa o kullanılır,
#      yoksa sessizliklerden otomatik bulunur (yanılabilir; Short üretirken baslar'ı JSON'a yazmak en sağlamı).
import sys, os, json, html as H, subprocess, argparse, re, shutil
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("spec"); ap.add_argument("workdir"); ap.add_argument("out", nargs="?")
ap.add_argument("--metin", action="store_true"); ap.add_argument("--onizleme", action="store_true")
ap.add_argument("--bolum", type=int, default=0); ap.add_argument("--is", dest="isci", type=int, default=4)
ap.add_argument("--fps", type=int, default=30)
A = ap.parse_args()
D = os.path.dirname(os.path.abspath(__file__)); SPEC_DIR = os.path.dirname(os.path.abspath(A.spec))
S = json.load(open(A.spec)); W = A.workdir; FPS = A.fps
NTOP = len(S["bolumler"])
if A.bolum: S["bolumler"] = S["bolumler"][A.bolum - 1:A.bolum]
ACC = S.get("accent", "#F5C542"); SR = 44100

# --- 1) beat listesini düzleştir ---
# her öğe: dict(beat, ses=("yeni", k) | ("short", bolum_idx, beat_idx) | None, rev=bool, ust, kaynak, bolum)
seq = []; yeni = []
def add(b, src, ust, kaynak="", rev=False, bol=None):
    seq.append(dict(b=b, src=src, rev=rev, ust=ust, kaynak=kaynak, bol=bol))
def add_new(b, ust, kaynak="", rev=False, bol=None):
    if b.get("say"): add(b, ("yeni", len(yeni)), ust, kaynak, rev, bol); yeni.append(b["say"].strip())
    else: add(b, None, ust, kaynak, rev, bol)
for b in S.get("giris", []): add_new(b, "")
for k, bo in enumerate(S["bolumler"]):
    no = (A.bolum or k + 1); ust = f"SORU {no}/{NTOP} · {bo['ad'].upper()}"
    add({"kart": True, "show": f"SORU {no}", "alt": bo["ad"], "sure": 2.4}, None, ust, bol=k)
    if bo.get("short"):
        sp = os.path.join(SPEC_DIR, bo["short"]); sj = json.load(open(sp)); sdir = os.path.dirname(sp)
        bb = [dict(x) for x in sj["beats"] if not x.get("end")]
        for x in bb:
            if x.get("img") and not os.path.isabs(x["img"]): x["img"] = os.path.join(sdir, x["img"])
        bo["_say"] = [x["say"] for x in sj["beats"]]; bo.setdefault("baslar", sj.get("baslar"))
        for i, x in enumerate(bb): add(x, ("short", k, i), ust, "", i == sj["reveal"], k)
    else:
        for i, x in enumerate(bo["beats"]): add_new(x, ust, "", i == bo.get("reveal", -1), k)
    for j, x in enumerate(bo.get("derin", [])):
        add_new(x, ust, bo.get("kaynak", ""), False, k)
        if j == 0: seq[-1]["ilk_derin"] = True
KAP = len(seq)
for b in S.get("kapanis", []): add_new(b, "")

if A.metin and not (A.out or "").endswith(".mp3"):
    t = "\n\n".join(yeni); print(t); print(f"\n--- {len(yeni)} beat, {len(t)} karakter ≈ {len(t)} ElevenLabs kredisi (multilingual v2), ~{len(t)/14/60:.1f} dk ---", file=sys.stderr)
    sys.exit()
if not A.out: sys.exit("çıktı yolu gerekli")

# --- 2) ses ---
def load(f):
    x, sr = sf.read(f, dtype="float32")
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    return x
def auto_split(mp3, texts, wdir, baslar=None):
    # Short'un tek parça sesini beat'lere böler: sessizlikleri aday kesim noktası alır, her beat'in süresi
    # metin uzunluğuyla orantılı olacak ve kesimler uzun sessizliklere düşecek şekilde dinamik programlamayla seçer.
    os.makedirs(wdir, exist_ok=True)
    if not baslar:
        r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-40dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
        st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
        T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout)
        pts = [(0.0, 0.0)] + [((a + b) / 2, b - a) for a, b in zip(st, en) if a > 0.3 and b < T - 0.1] + [(T, 0.0)]
        L = [len(t) for t in texts]; n = len(L); m = len(pts); rate = T / sum(L)
        if m - 2 < n - 1: sys.exit(f"{mp3}: {n} beat için yeterli sessizlik yok; bolum'e 'baslar' yaz")
        INF = 1e18; dp = [[INF] * m for _ in range(n + 1)]; bk = [[0] * m for _ in range(n + 1)]; dp[0][0] = 0
        for k in range(1, n + 1):
            for j in range(1, m):
                if (k < n) == (j == m - 1): continue
                for i in range(j):
                    if dp[k - 1][i] >= INF: continue
                    e = L[k - 1] * rate; c = dp[k - 1][i] + (pts[j][0] - pts[i][0] - e) ** 2 / e - 3 * pts[j][1]
                    if c < dp[k][j]: dp[k][j] = c; bk[k][j] = i
        j = m - 1; baslar = []
        for k in range(n, 0, -1): j = bk[k][j]; baslar.append(pts[j][0])
        baslar = baslar[::-1]
    subprocess.run(["python3", D + "/split.py", mp3, wdir] + [str(x) for x in baslar], check=True, capture_output=True)
    return baslar
if A.metin:  # --metin ses.mp3: ElevenLabs'ten gelen yeni anlatımı workdir/yeni/ içine otomatik böl
    print("başlangıçlar:", " ".join(f"{x:.2f}" for x in auto_split(A.out, yeni, W + "/yeni"))); sys.exit()
os.makedirs(W + "/fr", exist_ok=True)
for k, bo in enumerate(S["bolumler"]):
    if bo.get("short") and not os.path.exists(f"{W}/s{k:02d}/v00.wav"):
        auto_split(os.path.join(SPEC_DIR, bo["short_ses"]), bo["_say"], f"{W}/s{k:02d}", bo.get("baslar"))
aud = []; durs = []
for i, it in enumerate(seq):
    b = it["b"]; src = it["src"]
    if src is None: x = np.zeros(int(SR * b.get("sure", 2.0)), np.float32)
    elif src[0] == "short": x = load(f"{W}/s{src[1]:02d}/v{src[2]:02d}.wav")
    else:
        f = f"{W}/yeni/v{src[1]:02d}.wav"
        if os.path.exists(f): x = load(f)
        elif A.onizleme: x = np.zeros(int(SR * max(1.5, len(b["say"]) / 14)), np.float32)
        else: sys.exit(f"{f} yok: --metin çıktısını ElevenLabs'te üret, split.py ile {W}/yeni/ içine böl (ya da --onizleme)")
    pre = 0.5 if it["rev"] else 0.06
    post = max(0.6, len(b["adimlar"]) * 1.8 + 1.0 - len(x) / SR) if b.get("adimlar") else 0.18  # liste okunabilsin: madde başı ~1,8 sn
    x = np.concatenate([np.zeros(int(SR * pre), np.float32), x, np.zeros(int(SR * post), np.float32)])
    aud.append(x); durs.append(len(x) / SR)
aud[-1] = np.concatenate([aud[-1], np.zeros(int(SR * 20), np.float32)]); durs[-1] += 20  # son 20 sn: YouTube bitiş ekranı
sf.write(W + "/voice.wav", np.concatenate(aud), SR)
frames = []; starts = []; prev = 0; acc = 0
for d in durs:
    starts.append(prev / FPS); acc += d; f = round(acc * FPS); frames.append(f - prev); prev = f
TOT = prev / FPS

# YouTube bölümleri (ilk 0:00, her biri >=10 sn)
def ts(s): s = int(s); return f"{s//60}:{s%60:02d}"
ch = [(0, "Giriş")]
for i, it in enumerate(seq):
    if it["b"].get("kart"): ch.append((starts[i], f"{it['b']['show'].title()}: {it['b']['alt']}"))
if KAP < len(seq): ch.append((starts[KAP], "Puanın kaç?"))
open(os.path.splitext(A.out)[0] + ".bolumler.txt", "w").write("\n".join(f"{ts(t)} {n}" for t, n in ch) + "\n")

# --- 3) görüntü ---
FONTS = "file://" + os.path.abspath(D + "/../fonts/fonts.css")
CSS = f"""@import url('{FONTS}');
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:#07090C;color:#EDEFF2}}
#bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#263341 0%,#141B23 55%,#0B0D11 100%)}}
#ph{{position:absolute;inset:-80px;background-size:cover;background-position:center;filter:brightness(var(--b,.4)) saturate(.85)}}
canvas{{position:absolute;inset:0}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(0,0,0,.78) 100%)}}
.case{{position:absolute;top:56px;left:80px;font-family:'Courier Prime';font-weight:700;font-size:30px;letter-spacing:4px;color:#9AA7B4}}
.brand{{position:absolute;top:56px;right:80px;font-family:'Oswald';font-weight:700;font-size:30px;letter-spacing:6px;color:{ACC}}}
.txt{{position:absolute;left:180px;right:180px;top:50%;transform:translateY(-62%);text-align:center;font-family:'Anton';text-transform:uppercase;line-height:1.05;text-shadow:0 6px 30px rgba(0,0,0,.8)}}
.red{{color:#FF3B3B}}
.sub{{position:absolute;left:220px;right:220px;bottom:90px;text-align:center;font-family:'Oswald';font-weight:500;font-size:38px;line-height:1.3;color:#C9D1D9}}
.src{{position:absolute;right:80px;bottom:36px;font-family:'Courier Prime';font-size:24px;color:#7C8894}}
.stamp{{display:inline-block;border:12px solid #FF3B3B;color:#FF3B3B;padding:0 50px;transform:rotate(-6deg)}}
.list{{position:absolute;left:260px;right:220px;top:200px;font-family:'Oswald';font-weight:600;font-size:60px;line-height:1.25}}
.list h2{{font-family:'Anton';font-weight:400;font-size:84px;margin-bottom:28px;text-transform:uppercase}}
.list li{{list-style:none;margin:16px 0;display:flex;gap:28px;align-items:flex-start}}
.list li b{{font-family:'Anton';font-weight:400;color:{ACC};min-width:60px}}
.kart{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.kart .n{{font-family:'Anton';font-size:230px;line-height:1;color:{ACC}}}
.kart .a{{font-family:'Oswald';font-weight:700;font-size:72px;letter-spacing:4px;text-transform:uppercase;margin-top:20px}}
"""
JS = """
const cv=document.querySelector('canvas'),cx=cv.getContext('2d');
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const P=[...Array(80)].map(()=>({x:rnd()*1920,y:rnd()*1080,r:1+rnd()*4,v:40+rnd()*120,w:rnd()*6.28}));
const words=[];document.querySelectorAll('.txt').forEach(el=>{const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.textContent.split(/(\\s+)/).forEach(p=>{if(!p.trim()){f.appendChild(document.createTextNode(p));return}const s=document.createElement('span');s.style.display='inline-block';s.textContent=p;words.push(s);f.appendChild(s)});c.replaceWith(f)}else if(c.nodeType===1&&!c.classList.contains('stamp'))walk(c)})};walk(el)});
const stamp=document.querySelector('.stamp'),items=[...document.querySelectorAll('.list li')],kart=document.querySelector('.kart');
const back=x=>{x=Math.min(Math.max(x,0),1);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
window.setT=function(t,g,dur){
  cx.clearRect(0,0,1920,1080);
  const ph=document.getElementById('ph');if(ph)ph.style.transform=`translateX(${Math.sin(g/9)*30}px) scale(${1.05+t*0.012})`;
  // sade: yazı beat başında hemen tam görünür (beliriş animasyonu parlaklığı oynatıyordu)
  if(stamp){const x=(t-0.1)/0.22;stamp.style.opacity=x<=0?0:Math.min(x*1.4,1);const sc=x<1?3-2*ease(x):1+0.06*Math.exp(-(x-1)*3)*Math.cos((x-1)*9);stamp.style.transform=`rotate(-6deg) scale(${sc})`}
  items.forEach((li,i)=>{const at=0.2+i*Math.max(0.6,(dur-1.2)/items.length);const x=(t-at)/0.35;li.style.opacity=Math.min(Math.max(x,0),1);li.style.transform=`translateX(${(1-ease(x))*-40}px)`});
  if(kart){kart.style.opacity=1}
};
"""
def hl(t, red):
    t = H.escape(t)
    if red and H.escape(red) in t: t = t.replace(H.escape(red), f'<span class="red">{H.escape(red)}</span>', 1)
    return t
IMG = []; cur = None
for i, it in enumerate(seq):
    b = it["b"]
    if b.get("kart") or i == KAP or it.get("ilk_derin"): cur = None  # yeni bölüm, derin kısım ve kapanış sade arka planla açılır  # yeni bölüm sade arka planla açılır
    if b.get("img"): cur = "file://" + os.path.abspath(b["img"] if os.path.isabs(b["img"]) else os.path.join(SPEC_DIR, b["img"]))
    IMG.append(cur)
from PIL import Image, ImageStat
_BR = {}
def br(u):  # foto + yazı karesinin ortalama parlaklığı düz zeminle aynı kalsın
    if u not in _BR:
        m = ImageStat.Stat(Image.open(u[7:]).convert("L")).mean[0]
        _BR[u] = round(min(0.55, max(0.2, S.get("foto_hedef", 37.0) / m)), 3)
    return _BR[u]
def page(i):
    it = seq[i]; b = it["b"]
    if b.get("kart"):
        body = f'<div class="kart"><div class="n">{H.escape(b["show"])}</div><div class="a">{H.escape(b["alt"])}</div></div>'
    elif b.get("adimlar"):
        body = f'<div class="list"><h2>{hl(b.get("show",""), b.get("red"))}</h2><ul>' + "".join(f'<li><b>{n+1}</b><span>{H.escape(x)}</span></li>' for n, x in enumerate(b["adimlar"])) + "</ul></div>"
    elif b.get("big"):
        body = f'<div class="txt" style="font-size:230px"><span class="stamp">{H.escape(b["show"])}</span></div>'
    else:
        s = b.get("show", ""); fs = 140 if len(s) < 16 else 112 if len(s) < 26 else 92 if len(s) < 40 else 76
        body = f'<div class="txt" style="font-size:{fs}px">{hl(s, b.get("red"))}</div>'
    ph = f'<div id="ph" style="--b:{br(IMG[i])};background-image:url({IMG[i]})"></div>' if IMG[i] else ''
    sub = "" if b.get("kart") or not b.get("say") else f'<div class="sub">{H.escape(b.get("cap", b["say"]))}</div>'
    src = f'<div class="src">Kaynak: {H.escape(it["kaynak"])}</div>' if it["kaynak"] else ""
    case = "" if b.get("kart") or not it["ust"] else f'<div class="case">{H.escape(it["ust"])}</div>'
    return f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div id="bg"></div>{ph}<canvas width="1920" height="1080"></canvas><div class="vig"></div>{case}<div class="brand">NE YAPARDIN?</div>{body}{sub}{src}<script>{JS}</script></body></html>'
F0 = [round(s * FPS) for s in starts]
def render(idx):
    from playwright.sync_api import sync_playwright
    EXE = next(p for p in ("/opt/pw-browsers/chromium-1243/chrome-linux/chrome", "/opt/pw-browsers/chromium") if os.path.exists(p))
    with sync_playwright() as pw:
        br = pw.chromium.launch(**({"executable_path": EXE} if os.path.exists(EXE) else {})); pg = br.new_page(viewport={"width": 1920, "height": 1080})
        for i in idx:
            f = f"{W}/b{i:03d}.html"; open(f, "w").write(page(i)); pg.goto("file://" + f); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(120)
            for j in range(frames[i]):
                n = F0[i] + j; t = j / FPS
                pg.evaluate(f"setT({t},{n / FPS},{frames[i] / FPS})")
                pg.screenshot(path=f"{W}/fr/{n:06d}.jpg", type="jpeg", quality=88)
        br.close()
if __name__ == "__main__":
    shutil.rmtree(W + "/fr"); os.makedirs(W + "/fr")
    order = sorted(range(len(seq)), key=lambda i: -frames[i]); chunks = [[] for _ in range(A.isci)]; load_ = [0] * A.isci
    for i in order: k = load_.index(min(load_)); chunks[k].append(i); load_[k] += frames[i]
    with ThreadPoolExecutor(A.isci) as ex: list(ex.map(render, [c for c in chunks if c]))  # iş parçacığı başına ayrı tarayıcı
    # beat geçişlerinde 8 karelik (~0,27 sn) yumuşak geçiş: içerik değişince parlaklık sertçe zıplamasın
    from PIL import Image as _I
    for i in range(1, len(seq)):
        a = _I.open(f"{W}/fr/{F0[i] - 1:06d}.jpg"); K = min(8, frames[i])
        for j in range(K):
            fp = f"{W}/fr/{F0[i] + j:06d}.jpg"; _I.blend(a, _I.open(fp), (j + 1) / (K + 1)).save(fp, quality=88)
    subprocess.run(f"ffmpeg -loglevel error -y -framerate {FPS} -i {W}/fr/%06d.jpg -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p {W}/video.mp4", shell=True, check=True)

    # ses yatağı: kısık rüzgar + drone, her CEVAP anında yumuşak darbe (Short'larla aynı imza, daha kısık)
    sr2 = 48000; L = int((TOT + 0.5) * sr2); rng = np.random.default_rng(3); tt = np.arange(L) / sr2
    noise = rng.standard_normal(L).astype(np.float32)
    wind = np.convolve(noise, np.ones(400) / 400, "same") * 9 * (0.6 + 0.4 * np.sin(tt * 0.5))
    drone = 0.18 * np.sin(2 * np.pi * 55 * tt) + 0.10 * np.sin(2 * np.pi * 82.4 * tt) * (0.5 + 0.5 * np.sin(tt * 0.3))
    bed = ((wind + drone) * 0.6).astype(np.float32) * np.clip(tt / 1.0, 0, 1) * np.clip((TOT - tt) / 2.0, 0, 1)
    sfx = np.zeros(L, np.float32)
    t = np.arange(int(1.6 * sr2)) / sr2; nz = np.convolve(rng.standard_normal(len(t)) * np.exp(-t * 6), np.ones(30) / 30, "same")
    boom = (np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 2.5) + 1.2 * nz).astype(np.float32) * 0.6
    for i, it in enumerate(seq):
        if it["rev"]: i0 = int(starts[i] * sr2); n = min(len(boom), L - i0); sfx[i0:i0 + n] += boom[:n]
    mix = bed * 0.3 + sfx * 0.6; mix = mix / max(1e-6, np.abs(mix).max()) * 0.45
    sf.write(W + "/bed.wav", mix, sr2)
    subprocess.run(f"ffmpeg -loglevel error -y -i {W}/video.mp4 -i {W}/voice.wav -i {W}/bed.wav -filter_complex \"[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=11,apad[n];[2:a]volume=0.45[s];[n][s]amix=inputs=2:duration=first:normalize=0[a]\" -map 0:v -map \"[a]\" -c:v copy -c:a aac -b:a 192k -t {TOT:.2f} -movflags +faststart {A.out}", shell=True, check=True)
    # zorunlu kare kontrolü (Emre, 6 Ara: hiçbir videoda kararma/titreme yok):
    # anlık kararma/parlama her yerde, beat sınırlarındaki büyük parlaklık sıçraması da hata sayılır
    r = subprocess.run(["ffmpeg", "-i", A.out, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"], capture_output=True, text=True).stderr
    y = [float(l.split("=")[1]) for l in r.split() if l.startswith("lavfi.signalstats.YAVG=")]
    anlik = [i for i in range(1, len(y) - 3) if abs(y[i] - y[i - 1]) > 3 and abs(y[i + 3] - y[i - 1]) < 1.5]
    sicrama = [i for i in range(1, len(y)) if abs(y[i] - y[i - 1]) > 6]
    if anlik or sicrama:
        os.rename(A.out, A.out + ".BOZUK.mp4")
        sys.exit(f"KARE HATASI: {len(anlik)} anlık kararma/parlama, {len(sicrama)} sert parlaklık sıçraması (sn: {[round(i / FPS, 1) for i in (anlik + sicrama)[:10]]}). YAYINLAMA.")
    print("kare kontrolü temiz:", len(y), "kare")
    print(S["id"], f"{TOT/60:.1f} dk,", len(seq), "beat; bölümler:", os.path.splitext(A.out)[0] + ".bolumler.txt")
