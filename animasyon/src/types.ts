// ny_remotion.py bu yapıyı props.json olarak yazar.
export type Fx = 'toz' | 'yagmur' | 'kar' | 'kabarcik' | 'kul' | 'yok';

export type Bg = {
  type: 'clip' | 'img';
  src: string; // public/ altına göre yol (staticFile)
  clipDur?: number; // klibin süresi (sn); segmentten kısaysa yavaşlatılır
  still?: boolean; // hazır arka plan şeridi: hareket/zoom ekleme
};

export type Beat = {
  from: number; // başlangıç karesi
  frames: number; // süre (kare)
  show: string;
  red?: string;
  cap: string;
  big?: boolean;
  end?: boolean;
  bg?: Bg | null; // bu beat'te geçerli arka plan (önceki sürer)
  fx: Fx;
};

export type ShortProps = {
  id: string;
  caseLabel: string;
  accent: string;
  reveal: number; // CEVAP damgasının beat sırası
  totalFrames: number;
  sade?: boolean; // yazılar kelime kelime zıplamaz, beat başında hemen görünür (klipli Short)
  grain?: boolean; // film greni (klipli Short'ta kapalı)
  burst?: boolean; // CEVAP anında kıvılcım (varsayılan kapalı)
  beats: Beat[];
};
