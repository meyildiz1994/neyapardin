# 'Ne yapardın?' Short'u, Remotion + Three.js sürümü: json -> 1080x1920 mp4
# ny_short.py ile aynı JSON'u ve aynı vNN.wav ses parçalarını kullanır; ny_short.py'ye dokunmaz.
# Ek (isteğe bağlı) JSON alanları, ny_short.py bunları yok sayar:
#   üst düzey: "patlama": true  (CEVAP anında ince kıvılcımlar; varsayılan kapalı, sade kurgu daha iyi tuttu)
#              "fx": toz | yagmur | kar | kabarcik | kul | yok   (Three.js atmosferi, varsayılan "toz")
#   beat:      "clip": "klip/01_asansor_00.mp4"  (gerçekçi video klip; bir sonraki clip/img'e kadar sürer)
#              "clip_prompt": "..."  (gemini_klip.py bu açıklamadan Veo klibi üretir ve "clip"i doldurur)
#              "fx": beat'e özel atmosfer
# Kullanım (JSON'un klasöründen; workdir mutlak yol, içinde split.py'nin vNN.wav dosyaları):
#   python3 ../araclar/ny_remotion.py 01_asansor.json /mutlak/workdir /mutlak/cikti.mp4 [--gl angle|swangle]
import sys, os, json, shutil, subprocess, argparse
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("spec"); ap.add_argument("workdir"); ap.add_argument("out")
ap.add_argument("--gl", default="angle", help="Mac: angle (varsayılan), GPU'suz Linux sunucu: swangle")
ap.add_argument("--piper", default=None, help="vNN.wav yoksa Piper modeli (.onnx), acil yedek")
ap.add_argument("--concurrency", default=None)
ap.add_argument("--kare", default=None, help="önizleme: yalnızca bu karelerin PNG'sini çıkar, ör. 40,400 (video yapılmaz)")
a = ap.parse_args()

W = a.workdir; os.makedirs(W, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(D + "/.."); ANI = ROOT + "/animasyon"
S = json.load(open(a.spec)); B = S["beats"]; R = S["reveal"]; FPS = 30
SPEC_DIR = os.path.dirname(os.path.abspath(a.spec))

# 1) ses: ny_short.py ile birebir aynı zamanlama (açıklama öncesi 0.5 sn boşluk, sonda 1.2 sn)
aud = []; durs = []
for i, b in enumerate(B):
    f = f"{W}/v{i:02d}.wav"
    if not os.path.exists(f):
        if not a.piper: sys.exit(f"{f} yok: önce split.py ile ElevenLabs sesini böl (ya da --piper model.onnx ver)")
        subprocess.run(["python3", "-m", "piper", "-m", a.piper, "-f", f, "--length-scale", "1.05", "--sentence-silence", "0.25"],
                       input=b["say"].encode(), check=True, capture_output=True)
    x, sr = sf.read(f, dtype="float32")
    if x.ndim > 1: x = x.mean(axis=1)
    pre = 0.5 if i == R else 0.06
    x = np.concatenate([np.zeros(int(sr * pre), np.float32), x, np.zeros(int(sr * 0.18), np.float32)])
    aud.append(x); durs.append(len(x) / sr)
aud[-1] = np.concatenate([aud[-1], np.zeros(int(sr * 1.2), np.float32)]); durs[-1] += 1.2
sf.write(W + "/voice.wav", np.concatenate(aud), sr)
frames = []; starts = []; prev = 0; acc = 0
for d in durs:
    starts.append(prev); acc += d; f = round(acc * FPS); frames.append(f - prev); prev = f
TOTF = prev; TOT = TOTF / FPS; T_REV = starts[R] / FPS

# 2) medya: Remotion'un public/ klasörüne kopyala (staticFile ile okunur)
PUB = f"{ANI}/public"; RD = f"{PUB}/_render/{S['id']}"
shutil.rmtree(RD, ignore_errors=True); os.makedirs(RD)
if not os.path.exists(PUB + "/fonts"): shutil.copytree(ROOT + "/fonts", PUB + "/fonts")

def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def media(rel, kind):
    src = rel if os.path.isabs(rel) else os.path.join(SPEC_DIR, rel)
    if not os.path.exists(src): sys.exit(f"bulunamadı: {src}")
    name = f"{len(os.listdir(RD)):02d}_{os.path.basename(src)}"
    shutil.copy(src, f"{RD}/{name}")
    bg = {"type": kind, "src": f"_render/{S['id']}/{name}"}
    if kind == "clip": bg["clipDur"] = dur(src)
    return bg

HAS_CLIP = any(b.get("clip") for b in B)
# Klipli Short'ta 3B parçacık yok: sade, sabit görüntü (Emre, 6 Ara)
FX0 = S.get("fx", "yok")  # varsayılan sade: parçacık yok (Emre, 6 Ara)

def klip_seridi():
    """Klipleri ffmpeg ile tek, kare-kesin bir arka plan videosuna dizer.
    Her klip kendi bölümünü doldurur: kısaysa ağır çekime alınır (döngü/geri sarma yok), bölümler arası düz kesme.
    Remotion'da video arama/döngü kaynaklı tek karelik kararmaları kökten önler."""
    seg = []  # (başlangıç karesi, klip yolu)
    for i, b in enumerate(B):
        if b.get("clip") or b.get("img"):
            seg.append((starts[i], b.get("clip") or b.get("img"), bool(b.get("clip"))))
    if seg[0][0] != 0: seg[0] = (0,) + seg[0][1:]
    parts = []
    for k, (f0, rel, is_clip) in enumerate(seg):
        f1 = seg[k + 1][0] if k + 1 < len(seg) else TOTF
        n = f1 - f0; src = rel if os.path.isabs(rel) else os.path.join(SPEC_DIR, rel)
        out = f"{RD}/seg{k:02d}.mp4"; sec = n / FPS
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        if is_clip:
            d = dur(src); k_ = max(1.0, sec / d)  # gerekirse yavaşlat
            vf = f"setpts={k_:.5f}*PTS,fps={FPS}," + vf
            cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", src]
        else:
            vf = f"fps={FPS}," + vf
            cmd = ["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", src]
        vf += ",tpad=stop_mode=clone:stop=-1"
        subprocess.run(cmd + ["-vf", vf, "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)
        parts.append(out)
    open(f"{RD}/liste.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{RD}/liste.txt", "-c", "copy", f"{RD}/arka.mp4"], check=True)
    for x in parts: os.remove(x)
    return {"type": "clip", "src": f"_render/{S['id']}/arka.mp4", "clipDur": TOT + 1, "still": True}

ARKA = klip_seridi() if any(b.get("clip") or b.get("img") for b in B) else None  # her zaman tek parça arka plan
beats = []
for i, b in enumerate(B):
    if ARKA: bg = ARKA if i == 0 else None
    else: bg = media(b["clip"], "clip") if b.get("clip") else media(b["img"], "img") if b.get("img") else None
    beats.append({"from": starts[i], "frames": frames[i], "show": b["show"], "red": b.get("red"), "cap": b.get("cap", b["say"]),
                  "big": bool(b.get("big")), "end": bool(b.get("end")), "bg": bg, "fx": b.get("fx", FX0)})
props = {"id": S["id"], "caseLabel": S["case"], "accent": S.get("accent", "#F5C542"), "reveal": R, "totalFrames": TOTF, "burst": bool(S.get("patlama", False)), "grain": False, "sade": True, "beats": beats}
json.dump(props, open(W + "/props.json", "w"), ensure_ascii=False, indent=1)

# 3) görüntü: Remotion (Three.js WebGL dahil)
if not os.path.exists(ANI + "/node_modules"): subprocess.run(["npm", "ci", "--no-audit", "--no-fund"], cwd=ANI, check=True)
BX = ["--browser-executable=/opt/pw-browsers/chromium"] if a.gl == "swangle" and os.path.exists("/opt/pw-browsers/chromium") else []
if a.kare:
    for fr in a.kare.split(","):
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "NeYapardin", f"{W}/kare_{fr}.png", f"--props={W}/props.json",
                        f"--frame={fr}", f"--gl={a.gl}", "--log=warn"] + BX, cwd=ANI, check=True)
    sys.exit(f"önizleme kareleri: {W}/kare_*.png")
cmd = ["npx", "remotion", "render", "src/index.ts", "NeYapardin", W + "/video.mp4", f"--props={W}/props.json",
       f"--gl={a.gl}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted", "--log=warn"]
if a.concurrency: cmd.append(f"--concurrency={a.concurrency}")
cmd += BX  # bulut ortamında hazır Chromium; Mac'te Remotion kendi indirir
subprocess.run(cmd, cwd=ANI, check=True)

# 4) ses tasarımı + miks: ny_short.py ile aynı (rüzgar/drone yatağı, CEVAP'ta darbe, -14 LUFS)
sr2 = 48000; L = int((TOT + 0.5) * sr2); rng = np.random.default_rng(3); tt = np.arange(L) / sr2
noise = rng.standard_normal(L).astype(np.float32)
k = 400; wind = np.convolve(noise, np.ones(k) / k, "same") * 9 * (0.6 + 0.4 * np.sin(tt * 0.5))
drone = 0.18 * np.sin(2 * np.pi * 55 * tt) + 0.10 * np.sin(2 * np.pi * 82.4 * tt) * (0.5 + 0.5 * np.sin(tt * 0.3))
bed = (wind + drone).astype(np.float32); bed *= np.clip(tt / 1.0, 0, 1) * np.clip((TOT - tt) / 1.5, 0, 1)
sfx = np.zeros(L, np.float32)
t = np.arange(int(1.6 * sr2)) / sr2; n = np.convolve(rng.standard_normal(len(t)) * np.exp(-t * 6), np.ones(30) / 30, "same")
boom = (1.0 * np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 2.5) + 1.2 * n).astype(np.float32)
i0 = int(T_REV * sr2); sfx[i0:i0 + len(boom)] += boom[:L - i0]
bed[i0:int((T_REV + 0.5) * sr2)] *= np.linspace(1, 0.3, len(bed[i0:int((T_REV + 0.5) * sr2)]))
mix = bed * 0.35 + sfx * 0.6; mix = mix / max(1e-6, np.abs(mix).max()) * 0.5
sf.write(W + "/bed.wav", mix, sr2)
subprocess.run(f"ffmpeg -loglevel error -y -i {W}/video.mp4 -i {W}/voice.wav -i {W}/bed.wav -filter_complex \"[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=11,apad[n];[2:a]volume=0.5[s];[n][s]amix=inputs=2:duration=first:normalize=0[a]\" -map 0:v -map \"[a]\" -c:v copy -c:a aac -b:a 192k -t {TOT:.2f} -movflags +faststart {a.out}", shell=True, check=True)
# 5) zorunlu kare kontrolü: tek/birkaç karelik kararma ya da parlama varsa çıktı REDDEDİLİR
r = subprocess.run(["ffmpeg", "-i", a.out, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"], capture_output=True, text=True).stderr
y = [float(l.split("=")[1]) for l in r.split() if l.startswith("lavfi.signalstats.YAVG=")]
kes = {s_ for s_ in starts}  # beat sınırları (yazı/sahne değişimi) meşru
bad = [i for i in range(1, len(y) - 3) if i not in kes and abs(y[i] - y[i - 1]) > 3 and abs(y[i + 3] - y[i - 1]) < 1.5]
if bad:
    os.rename(a.out, a.out + ".BOZUK.mp4")
    sys.exit(f"KARE HATASI: {len(bad)} anlık kararma/parlama (ilk kareler: {bad[:8]}). Çıktı {a.out}.BOZUK.mp4 olarak ayrıldı, YAYINLAMA.")
print("kare kontrolü temiz:", len(y), "kare")
print(S["id"], round(TOT, 1), "s, reveal at", round(T_REV, 1), "->", a.out)
