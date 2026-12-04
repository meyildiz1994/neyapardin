// ny_remotion.py bu yapıyı props.json olarak yazar.
export type Fx = 'toz' | 'yagmur' | 'kar' | 'kabarcik' | 'kul' | 'yok';

export type Bg = {
  type: 'clip' | 'img';
  src: string; // public/ altına göre yol (staticFile)
  clipDur?: number; // klibin süresi (sn); segmentten kısaysa yavaşlatılır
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
  burst?: boolean; // CEVAP anında kıvılcım (varsayılan kapalı)
  beats: Beat[];
};
