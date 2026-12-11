"""b00..b09/voice.mp3 -> voice.wav (48 kHz mono), her bölüm zaman.py'deki yerine. python ses_birlestir.py"""
import subprocess, sys
import numpy as np
import soundfile as sf
from zaman import bolumler, HERE
ch, T, end = bolumler()
SR = 48000
out = np.zeros(int(end * SR) + SR, np.float32)
for (name, dur, _), t0 in zip(ch, T):
    mp3 = HERE / name / 'voice.mp3'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp3), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    i0 = int(t0 * SR)
    out[i0:i0 + len(a)] += a[:len(out) - i0]
    print(name, round(t0, 2), round(len(a) / SR, 2), 'beklenen', dur)
sf.write(HERE / 'voice.wav', out[:int(end * SR)], SR, subtype='PCM_16')
print('VOICE_OK', round(end, 2), 's')
