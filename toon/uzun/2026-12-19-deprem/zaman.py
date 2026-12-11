"""Ortak zamanlama: bölüm başlangıçları (sn). story.py ile aynı sabitler."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
GAP, LEAD, TAIL = 1.8, .4, 1.6  # story.py ile aynı olmalı


def bolumler():
    ch = []
    for l in open(HERE / 'satirlar.txt', encoding='utf-8'):
        if l.startswith('#') or not l.strip():
            continue
        q = l.split()
        ch.append((q[0], float(q[1]), [float(x) for x in q[2:]]))
    T, t = [], LEAD
    for i, (_, d, _) in enumerate(ch):
        if i:
            t += GAP
        T.append(t)
        t += d
    return ch, T, t + TAIL
