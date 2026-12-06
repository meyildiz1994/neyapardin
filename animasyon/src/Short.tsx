// 'Ne yapardın?' Short'u: gerçek/AI video klip veya fotoğraf arka planı + Three.js atmosfer + kinetik yazı.
// Format kuralları ny_short.py ile aynı: üst etiket, büyük yazı, kırmızı vurgu, CEVAP damgası, alt yazı, sayaç YOK.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, Loop, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {Scene3D} from './Scene3D';
import {backOut, clamp01, easeOut} from './rand';
import type {Bg, Beat, ShortProps} from './types';

const FADE = 10; // arka planlar arası geçiş (kare)

const useFonts = () => {
  const [h] = useState(() => delayRender('fontlar'));
  useEffect(() => {
    const fams = ['Anton', 'Oswald', 'Courier Prime'];
    Promise.all(fams.map((f) => document.fonts.load(`700 40px "${f}"`).catch(() => null)))
      .then(() => document.fonts.ready)
      .then(() => continueRender(h));
  }, [h]);
};

type Seg = {from: number; to: number; bg: Bg};
const segments = (beats: Beat[], total: number): Seg[] => {
  const out: Seg[] = [];
  beats.forEach((b) => {
    if (!b.bg) return;
    if (out.length) out[out.length - 1].to = b.from;
    out.push({from: b.from, to: total, bg: b.bg});
  });
  return out;
};

const Background: React.FC<{seg: Seg; first: boolean}> = ({seg, first}) => {
  const frame = useCurrentFrame(); // Sequence içinde: segment başından itibaren
  const {fps} = useVideoConfig();
  const len = seg.to - seg.from + (first ? 0 : FADE);
  const op = first ? 1 : interpolate(frame, [0, FADE], [0, 1], {extrapolateRight: 'clamp'});
  const k = frame / Math.max(1, len);
  const isClip = seg.bg.type === 'clip';
  // klipte hafif itme, fotoğrafta daha belirgin dolly + kayma (Ken Burns)
  const sc = seg.bg.still ? 1 : isClip ? 1.03 + 0.05 * k : 1.08 + 0.14 * k;
  const tx = isClip ? 0 : Math.sin(frame / fps / 3) * 22;
  const style: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover'};
  let inner: React.ReactNode;
  if (isClip) {
    const segSec = len / fps;
    const clipSec = seg.bg.clipDur ?? segSec;
    // Klip segmentten kısaysa en fazla %50'ye kadar ağır çekim, yine yetmezse döngü.
    const rate = Math.max(0.5, Math.min(1, clipSec / segSec));
    const loopFrames = Math.max(1, Math.floor((clipSec / rate) * fps) - 1);
    inner = (
      <Loop durationInFrames={loopFrames}>
        <OffthreadVideo src={staticFile(seg.bg.src)} muted playbackRate={rate} style={style} />
      </Loop>
    );
  } else {
    inner = <Img src={staticFile(seg.bg.src)} style={style} />;
  }
  return (
    <AbsoluteFill style={{opacity: op}}>
      <AbsoluteFill style={{transform: `translateX(${tx}px) scale(${sc})`, filter: isClip ? 'brightness(.6) contrast(1.08) saturate(.92)' : 'brightness(.48) contrast(1.1) saturate(.85)'}}>
        {inner}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'overlay', opacity: 0.13, pointerEvents: 'none'}}>
      <svg width="1080" height="1920">
        <filter id="g">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 97} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#g)" />
      </svg>
    </AbsoluteFill>
  );
};

const words = (show: string, red?: string) => {
  const i0 = red ? show.indexOf(red) : -1;
  const i1 = i0 + (red ? red.length : 0);
  const out: {w: string; red: boolean}[] = [];
  let pos = 0;
  show.split(/(\s+)/).forEach((p) => {
    if (p.trim()) out.push({w: p, red: i0 >= 0 && pos >= i0 && pos < i1});
    pos += p.length;
  });
  return out;
};

const BeatText: React.FC<{b: Beat; accent: string; first: boolean; sade: boolean}> = ({b, accent, first, sade}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  // İlk beat: soru ilk karede tam görünür (ilk 3 saniye kuralı), animasyon beklemez.
  // Sade modda animasyon yok: yazı beat'in ilk karesinden itibaren tam görünür, ekran boş kalmaz.
  const t = frame / fps + (first || sade ? 5 : 0);
  const fs = b.show.length < 16 ? 150 : b.show.length < 26 ? 118 : 100;
  let body: React.ReactNode;
  if (b.big) {
    const x = (t - 0.1) / 0.22;
    const op = x <= 0 ? 0 : Math.min(x * 1.4, 1);
    const sc = x < 1 ? 3 - 2 * easeOut(x) : 1 + 0.06 * Math.exp(-(x - 1) * 3) * Math.cos((x - 1) * 9);
    body = (
      <div className="txt" style={{top: 700, fontSize: 300}}>
        <span className="stamp" style={{opacity: op, transform: `rotate(-7deg) scale(${sc})`}}>{b.show}</span>
      </div>
    );
  } else {
    body = (
      <div className="txt" style={{fontSize: fs}}>
        {words(b.show, b.red).map((w, i) => {
          const x = (t - 0.08 - i * 0.11) / 0.32;
          return (
            <React.Fragment key={i}>
              {i > 0 ? ' ' : ''}
              <span className={w.red ? 'red' : undefined} style={{display: 'inline-block', opacity: clamp01(x * 2), transform: `translateY(${(1 - backOut(x)) * -70}px) scale(${1 + 0.3 * (1 - easeOut(x))})`}}>
                {w.w}
              </span>
            </React.Fragment>
          );
        })}
      </div>
    );
  }
  const subOp = clamp01(t / 0.25);
  return (
    <AbsoluteFill>
      {b.end && (
        <div className="clock">
          <div className="lb" style={{color: accent}}>YORUMLARA YAZ</div>
          <div className="t" style={{color: accent, transform: `scale(${1 + 0.05 * Math.sin(t * 5)})`}}>?</div>
        </div>
      )}
      {body}
      <div className="sub" style={{opacity: subOp}}>{b.cap}</div>
    </AbsoluteFill>
  );
};

const css = (fontsUrl: string) => `@import url('${fontsUrl}');
.case{position:absolute;top:110px;left:0;right:0;text-align:center;font-family:'Courier Prime';font-weight:700;font-size:34px;letter-spacing:4px;color:#B5C0CB;text-shadow:0 2px 12px rgba(0,0,0,.9)}
.clock{position:absolute;top:170px;left:0;right:0;text-align:center}
.clock .lb{font-family:'Oswald';font-weight:700;font-size:44px;letter-spacing:12px}
.clock .t{font-family:'Anton';font-size:190px;line-height:1;text-shadow:0 0 40px rgba(0,0,0,.5)}
.txt{position:absolute;left:70px;right:70px;top:760px;text-align:center;font-family:'Anton';text-transform:uppercase;line-height:1.04;color:#EDEFF2;text-shadow:0 6px 30px rgba(0,0,0,.85),0 0 4px rgba(0,0,0,.6)}
.red{color:#FF3B3B}
.sub{position:absolute;left:90px;right:90px;top:1500px;text-align:center;font-family:'Oswald';font-weight:500;font-size:40px;line-height:1.3;color:#D5DCE3;text-shadow:0 2px 14px rgba(0,0,0,.95)}
.stamp{display:inline-block;border:12px solid #FF3B3B;color:#FF3B3B;padding:0 40px;background:rgba(10,0,0,.25);box-shadow:0 0 60px rgba(255,40,40,.35)}
`;

export const Short: React.FC<ShortProps> = (p) => {
  useFonts();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const segs = segments(p.beats, p.totalFrames);
  const cur = [...p.beats].reverse().find((b) => frame >= b.from) ?? p.beats[0];
  const rv = p.beats[p.reveal];
  const tr = (frame - rv.from) / fps;
  const shake = !p.sade && tr >= 0 && tr < 0.35 ? 10 * (1 - tr / 0.35) : 0;
  return (
    <AbsoluteFill style={{background: '#07090C', overflow: 'hidden'}}>
      <style>{css(staticFile('fonts/fonts.css'))}</style>
      <AbsoluteFill style={{transform: shake ? `translate(${Math.sin(tr * 90) * shake}px,${Math.cos(tr * 70) * shake}px)` : undefined}}>
        <AbsoluteFill style={{inset: -60}}>
          <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 38%,#1B2733 0%,#0B1016 55%,#050608 100%)'}} />
          {segs.map((s, i) => (
            <Sequence key={i} from={i === 0 ? s.from : s.from - FADE} durationInFrames={s.to - s.from + (i === 0 ? 0 : FADE)}>
              <Background seg={s} first={i === 0} />
            </Sequence>
          ))}
        </AbsoluteFill>
        <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,.25) 45%,rgba(0,0,0,.25) 62%,rgba(0,0,0,.7) 100%)'}} />
        <ThreeCanvas width={1080} height={1920} camera={{fov: 50, position: [0, 0, 10]}} gl={{antialias: true, alpha: true, preserveDrawingBuffer: true}} style={{position: 'absolute', inset: 0}}>
          <Scene3D fx={cur.fx} revealFrame={rv.from} burst={!!p.burst} />
        </ThreeCanvas>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(0,0,0,.75) 100%)'}} />
        <div className="case">{p.caseLabel}</div>
        {p.beats.map((b, i) => (
          <Sequence key={i} from={b.from} durationInFrames={b.frames}>
            <BeatText b={b} accent={p.accent} first={i === 0} sade={!!p.sade} />
          </Sequence>
        ))}
      </AbsoluteFill>
      {p.grain !== false && <Grain />}
    </AbsoluteFill>
  );
};
