"""Linux/cloud version of toon_render_all.ps1 (no PowerShell, no Blender app: uses the pip `bpy` module via bl_shim.py).
python toon_run.py <reel> [--name full_v1] [--res 100] [--samples 16] [--n 4] [--audio wav] [--world] [--no-captions]
Same steps: world -> story check -> cards (4 procs) -> N render procs on disjoint frames -> PNG check -> compose."""
import argparse, glob, os, subprocess, sys
from pathlib import Path
K = Path(__file__).resolve().parent
PY = sys.executable
p = argparse.ArgumentParser()
p.add_argument('reel'); p.add_argument('--name', default='full_v1'); p.add_argument('--res', type=int, default=100)
p.add_argument('--samples', type=int, default=16); p.add_argument('--n', type=int, default=4); p.add_argument('--audio', default='')
p.add_argument('--world', action='store_true'); p.add_argument('--step', type=int, default=1); p.add_argument('--no-captions', action='store_true')
a = p.parse_args()
R = Path(a.reel).resolve(); T = R / 'toon'; FR = T / f'_frames_{a.name}'
FR.mkdir(parents=True, exist_ok=True)
audio = a.audio or str(R / ('voice_polished.wav' if (R / 'voice_polished.wav').exists() else 'voice.wav'))
def bl(blend, script, *args, log=None):
    cmd = [PY, str(K / 'bl_shim.py'), blend, str(K / script), '--', *map(str, args)]
    return subprocess.Popen(cmd, stdout=open(log, 'w') if log else None, stderr=subprocess.STDOUT if log else None)
if a.world or not (T / 'world.blend').exists():
    bl('-', 'toon_world.py', R, T / 'world.blend', log=T / '_world.log').wait()
    print(''.join(l for l in open(T / '_world.log') if 'WORLD_OK' in l or 'Error' in l or 'Traceback' in l)[:2000])
subprocess.run([PY, str(K / 'toon_story.py'), str(R)], check=False)
sys.path.insert(0, str(K)); from toon_story import load_story
S_ = load_story(str(R)); L = S_.LEN
ST = {s for _, s, _ in S_.SHOTS}
FRAMES = [f for f in range(L) if f % a.step == 0 or f in ST]
cs = [subprocess.Popen([PY, str(K / 'toon_cards.py'), str(R), str(T / '_cards'), ','.join(str(f) for f in FRAMES if f % 4 == i)],
                       stdout=open(T / f'_cards_{i}.log', 'w'), stderr=subprocess.STDOUT) for i in range(4)]
[c.wait() for c in cs]
have = {int(Path(x).stem.split('_')[-1]) for x in glob.glob(str(FR / '*.png'))}
ps = []
for i in range(a.n):
    lst = [str(f) for f in FRAMES if f % a.n == i and f not in have]
    if not lst: continue
    if len(lst) == 1: lst *= 2
    ps.append(bl(str(T / 'world.blend'), 'toon_render.py', R, T / '_cards', FR, a.res, a.samples, ','.join(lst), log=T / f'_render_{i}.log'))
[x.wait() for x in ps]
from PIL import Image
bad = 0
for f in glob.glob(str(FR / '*.png')):
    try: Image.open(f).load()
    except Exception: os.remove(f); bad += 1
print('PNG', len(glob.glob(str(FR / '*.png'))), 'broken removed', bad)
opt = ['--no-captions'] if a.no_captions else []
if (R / 'voice_words.json').exists(): opt += ['--words', str(R / 'voice_words.json')]
subprocess.run([PY, str(K / 'toon_compose.py'), str(R), str(FR), str(T / f'{a.name}.mp4'), '--audio', audio, *opt])
# Ne Yapardin? kurali: her ciktiyi kare kare tara (ani kararma / tek kare araya girme). Supheli ise .BOZUK.mp4 yap.
out = T / f'{a.name}.mp4'
if out.exists():
    r = subprocess.run([PY, str(K / 'kare_tarama.py'), str(out)], capture_output=True, text=True).stdout.strip()
    print(r)
    if 'pheli: 0' not in r:
        out.rename(out.with_suffix('.BOZUK.mp4'))
        print('KARE TARAMASI BASARISIZ ->', out.with_suffix('.BOZUK.mp4'))
