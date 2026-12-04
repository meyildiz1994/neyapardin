# ElevenLabs tek parça sesini beat'lere böler (ny_short.py bu vNN.wav dosyalarını görünce Piper'ı atlar).
# Kullanım: python3 split.py <ses.mp3> <workdir> <beat1_baslangic> <beat2_baslangic> ...
# Başlangıçlar: creative_get_flow_run_status'un "words" listesinde her beat'in İLK kelimesinin "start" değeri (sn).
import subprocess, sys, os
src, w, st = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]
os.makedirs(w, exist_ok=True)
for i, s in enumerate(st):
    a = max(0, s - 0.03); e = st[i + 1] - 0.03 if i + 1 < len(st) else 999
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ss", str(a), "-to", str(e),
                    "-af", "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "44100", "-ac", "1", f"{w}/v{i:02d}.wav"], check=True)
print(len(st), "beat yazıldı:", w)
