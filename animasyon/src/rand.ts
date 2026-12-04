// Her karede aynı sonucu veren tohumlu rastgele (Remotion kareleri paralel ve sırasız render eder).
export const seeded = (seed: number) => {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
};
export const clamp01 = (x: number) => Math.min(Math.max(x, 0), 1);
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
export const backOut = (x: number) => {
  x = clamp01(x);
  const c = 1.9;
  return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
};
