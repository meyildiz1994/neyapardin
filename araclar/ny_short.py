# 'Ne yapardın?' Short'u: json -> 1080x1920 mp4 (Piper Türkçe ses, cevaba geri sayım, beat başına arka plan fotoğrafı, kinetik yazı)
# beat alanları: say, show, red, cap, big, end, img (yol, isteğe bağlı; yoksa önceki foto sürer)
# python3 gizem_short.py <short.json> <workdir> <piper_model.onnx> <out.mp4> [length_scale]
import sys, os, json, html as H, subprocess, numpy as np, soundfile as sf
spec_file, W, MODEL, OUT = sys.argv[1:5]
LS = sys.argv[5] if len(sys.argv) > 5 else "1.05"
D = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(spec_file)); B = S["beats"]; R = S["reveal"]
os.makedirs(W + "/fr", exist_ok=True)
FONTS = "file://" + os.path.abspath(D + "/../fonts/fonts.css")
ACC = S.get("accent", "#F5C542")
EXE = next(p for p in ("/opt/pw-browsers/chromium-1243/chrome-linux/chrome", "/opt/pw-browsers/chromium") if os.path.exists(p))
FPS = 30

# 1) ses: her beat için Piper
aud = []; durs = []
for i, b in enumerate(B):
    f = f"{W}/v{i:02d}.wav"
    if not os.path.exists(f):
        subprocess.run(["python3", "-m", "piper", "-m", MODEL, "-f", f, "--length-scale", LS, "--sentence-silence", "0.25"],
                       input=b["say"].encode(), check=True, capture_output=True)
    a, sr = sf.read(f, dtype="float32")
    pre = 0.5 if i == R else 0.06  # açıklamadan önce kısa sessizlik (darbe sesi için)
    a = np.concatenate([np.zeros(int(sr * pre), np.float32), a, np.zeros(int(sr * 0.18), np.float32)])
    aud.append(a); durs.append(len(a) / sr)
aud[-1] = np.concatenate([aud[-1], np.zeros(int(sr * 1.2), np.float32)]); durs[-1] += 1.2
voice = np.concatenate(aud); sf.write(W + "/voice.wav", voice, sr)
frames = []; prev = 0; acc = 0; starts = []
for d in durs:
    starts.append(prev / FPS); acc += d; f = round(acc * FPS); frames.append(f - prev); prev = f
TOT = sum(frames) / FPS; T_REV = starts[R]

CSS = f"""@import url('{FONTS}');
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:#07090C;color:#EDEFF2}}
#bg{{position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 38%,#1B2733 0%,#0B1016 55%,#050608 100%)}}
#ph{{position:absolute;inset:-80px;background-size:cover;background-position:center;filter:brightness(.42) saturate(.85)}}
canvas{{position:absolute;inset:0}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(0,0,0,.75) 100%)}}
.case{{position:absolute;top:110px;left:0;right:0;text-align:center;font-family:'Courier Prime';font-weight:700;font-size:34px;letter-spacing:4px;color:#9AA7B4}}
.clock{{position:absolute;top:170px;left:0;right:0;text-align:center}}
.clock .lb{{font-family:'Oswald';font-weight:700;font-size:44px;letter-spacing:12px;color:{ACC}}}
.clock .t{{font-family:'Anton';font-size:190px;line-height:1;color:{ACC};text-shadow:0 0 40px rgba(0,0,0,.5)}}
.bar{{position:absolute;top:470px;left:140px;right:140px;height:10px;background:rgba(255,255,255,.12)}}
.bar i{{display:block;height:100%;background:{ACC}}}
.txt{{position:absolute;left:70px;right:70px;top:760px;text-align:center;font-family:'Anton';text-transform:uppercase;line-height:1.04;text-shadow:0 6px 30px rgba(0,0,0,.8)}}
.red{{color:#FF3B3B}}
.sub{{position:absolute;left:90px;right:90px;top:1500px;text-align:center;font-family:'Oswald';font-weight:500;font-size:40px;line-height:1.3;color:#C9D1D9}}
.stamp{{display:inline-block;border:12px solid #FF3B3B;color:#FF3B3B;padding:0 40px;transform:rotate(-7deg)}}
"""
MT_OLD = '<svg id="mt" viewBox="0 0 1200 900" preserveAspectRatio="none"><path d="M0 900 L0 560 L160 430 L260 500 L420 300 L520 380 L640 250 L780 420 L900 340 L1060 470 L1200 400 L1200 900 Z" fill="#0F151C"/><path d="M0 900 L0 700 L200 600 L380 680 L560 540 L740 660 L920 580 L1200 690 L1200 900 Z" fill="#0A0E13"/><path d="M420 300 L470 340 L455 345 L500 372 L520 380 L640 250 L600 300 L620 305 L580 330" fill="none" stroke="#2A3846" stroke-width="5"/></svg>'

def hl(t, red):
    t = H.escape(t)
    if red and H.escape(red) in t: t = t.replace(H.escape(red), f'<span class="red">{H.escape(red)}</span>', 1)
    return t

JS = """
const cv=document.querySelector('canvas'),cx=cv.getContext('2d');
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const P=[...Array(70)].map(()=>({x:rnd()*1080,y:rnd()*1920,r:1+rnd()*4,v:60+rnd()*160,w:rnd()*6.28}));
const words=[];document.querySelectorAll('.txt').forEach(el=>{const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.textContent.split(/(\\s+)/).forEach(p=>{if(!p.trim()){f.appendChild(document.createTextNode(p));return}const s=document.createElement('span');s.style.display='inline-block';s.textContent=p;words.push(s);f.appendChild(s)});c.replaceWith(f)}else if(c.nodeType===1&&!c.classList.contains('stamp'))walk(c)})};walk(el)});
const stamp=document.querySelector('.stamp');
const back=x=>{x=Math.min(Math.max(x,0),1);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
window.setT=function(t,g,clock,prog,shake){
  cx.clearRect(0,0,1080,1920);
  P.forEach(p=>{const y=(p.y+g*p.v)%1980-30,x=(p.x+Math.sin(g*0.8+p.w)*30+g*25)%1100;cx.globalAlpha=0.08+p.r/30;cx.fillStyle='#E8EEF4';cx.beginPath();cx.arc(x,y,p.r,0,6.28);cx.fill()});
  document.getElementById('bg').style.transform=`scale(${1.04+0.03*Math.sin(g/6)})`;
  const ph=document.getElementById('ph');if(ph)ph.style.transform=`translateX(${Math.sin(g/9)*30}px) scale(${1.05+t*0.02})`;
  words.forEach((w,i)=>{const x=(t-0.08-i*0.11)/0.32;w.style.opacity=Math.min(Math.max(x*2,0),1);w.style.transform=`translateY(${(1-back(x))*-70}px) scale(${1+0.3*(1-ease(x))})`});
  if(stamp){const x=(t-0.1)/0.22;stamp.style.opacity=x<=0?0:Math.min(x*1.4,1);const sc=x<1?3-2*ease(x):1+0.06*Math.exp(-(x-1)*3)*Math.cos((x-1)*9);stamp.style.transform=`rotate(-7deg) scale(${sc})`}
  const c=document.querySelector('.clock .t');if(c)c.textContent=clock;
  const b=document.querySelector('.bar i');if(b)b.style.width=(prog*100)+'%';
  document.body.style.transform=shake?`translate(${Math.sin(t*90)*shake}px,${Math.cos(t*70)*shake}px)`:'';
};
"""

IMG = {}
cur = None
for i, b in enumerate(B):
    if b.get('img'): cur = 'file://' + os.path.abspath(b['img'])
    IMG[i] = cur

def page(i, b):
    revealed = i >= R
    fs = 150 if len(b["show"]) < 16 else 118 if len(b["show"]) < 26 else 100
    if b.get("big"):
        body = f'<div class="txt" style="top:700px;font-size:300px"><span class="stamp">{H.escape(b["show"])}</span></div>'
    else:
        body = f'<div class="txt" style="font-size:{fs}px">{hl(b["show"], b.get("red"))}</div>'
    lb = "CEVAP" if revealed else "CEVABA"
    clock = '<div class="clock"><div class="lb">%s</div><div class="t">0:00</div></div><div class="bar"><i></i></div>' % lb
    if not S.get("countdown", False): clock = ''
    if b.get("end"): clock = '<div class="clock"><div class="lb">YORUMLARA YAZ</div><div class="t">?</div></div>'
    ph = f'<div id="ph" style="background-image:url({IMG[i]})"></div>' if IMG[i] else ''
    sub = f'<div class="sub">{H.escape(b.get("cap", b["say"]))}</div>'
    return f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div id="bg"></div>{ph}<canvas width="1080" height="1920"></canvas><div class="vig"></div><div class="case">{H.escape(S["case"])}</div>{clock}{body}{sub}<script>{JS}</script></body></html>'

# 2) kareler (her kare ayrı: sayaç ve kar sürekli hareket ediyor)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=EXE); pg = br.new_page(viewport={"width": 1080, "height": 1920})
    n = 0
    for i, b in enumerate(B):
        f = f"{W}/b{i:02d}.html"; open(f, "w").write(page(i, b)); pg.goto("file://" + f); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(120)
        for j in range(frames[i]):
            g = n / FPS; t = j / FPS
            if i < R:
                left = max(0.0, T_REV - g); clock = f"0:{int(np.ceil(left)):02d}"; prog = left / T_REV
            else:
                clock = "0:00"; prog = 0
            if b.get("end"): clock = "?"  # son beat: sayaç değil soru işareti
            shake = 10 * max(0, 1 - t / 0.35) if (i == R) else 0
            pg.evaluate(f"setT({t},{g},'{clock}',{prog},{shake})")
            pg.screenshot(path=f"{W}/fr/{n:05d}.jpg", type="jpeg", quality=90); n += 1
    br.close()
subprocess.run(f"ffmpeg -loglevel error -y -framerate {FPS} -i {W}/fr/%05d.jpg -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p {W}/video.mp4", shell=True, check=True)

# 3) ses tasarımı: rüzgar + alçak drone, saniye tıkları (son 5 sn daha sert), açıklamada darbe
sr2 = 48000; L = int((TOT + 0.5) * sr2); rng = np.random.default_rng(3); tt = np.arange(L) / sr2
noise = rng.standard_normal(L).astype(np.float32)
k = 400; wind = np.convolve(noise, np.ones(k) / k, "same") * 9 * (0.6 + 0.4 * np.sin(tt * 0.5))
drone = 0.18 * np.sin(2 * np.pi * 55 * tt) + 0.10 * np.sin(2 * np.pi * 82.4 * tt) * (0.5 + 0.5 * np.sin(tt * 0.3))
bed = (wind + drone).astype(np.float32)
bed *= np.clip(tt / 1.0, 0, 1) * np.clip((TOT - tt) / 1.5, 0, 1)
sfx = np.zeros(L, np.float32)
def tick(strong):
    t = np.arange(int(0.05 * sr2)) / sr2; n = rng.standard_normal(len(t)); n = n - np.convolve(n, np.ones(5) / 5, "same")
    return (n * np.exp(-t * 150) * (0.9 if strong else 0.45) + np.sin(2 * np.pi * (1800 if strong else 1200) * t) * np.exp(-t * 120) * 0.3).astype(np.float32)
def boom():
    t = np.arange(int(1.6 * sr2)) / sr2; n = np.convolve(rng.standard_normal(len(t)) * np.exp(-t * 6), np.ones(30) / 30, "same")
    return (1.0 * np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 2.5) + 1.2 * n).astype(np.float32)
s = 1.0
while S.get("countdown", False) and s < T_REV - 0.05:
    left = T_REV - s; x = tick(left <= 5); i0 = int(s * sr2); sfx[i0:i0 + len(x)] += x; s += 1.0
x = boom(); i0 = int(T_REV * sr2); sfx[i0:i0 + len(x)] += x[:L - i0]
bed[int(T_REV * sr2):int((T_REV + 0.5) * sr2)] *= np.linspace(1, 0.3, int(0.5 * sr2))
mix = bed * 0.35 + sfx * 0.6
mix = mix / max(1e-6, np.abs(mix).max()) * 0.5
sf.write(W + "/bed.wav", mix, sr2)
subprocess.run(f"ffmpeg -loglevel error -y -i {W}/video.mp4 -i {W}/voice.wav -i {W}/bed.wav -filter_complex \"[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=11,apad[n];[2:a]volume=0.5[s];[n][s]amix=inputs=2:duration=first:normalize=0[a]\" -map 0:v -map \"[a]\" -c:v copy -c:a aac -b:a 192k -t {TOT:.2f} -movflags +faststart {OUT}", shell=True, check=True)
print(S["id"], round(TOT, 1), "s, reveal at", round(T_REV, 1))
