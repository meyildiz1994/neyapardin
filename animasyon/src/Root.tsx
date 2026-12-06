import React from 'react';
import {Composition} from 'remotion';
import {Short} from './Short';
import type {ShortProps} from './types';

const ornek: ShortProps = {
  id: 'ornek',
  caseLabel: 'NE YAPARDIN? #0',
  accent: '#F5C542',
  reveal: 1,
  totalFrames: 180,
  beats: [
    {from: 0, frames: 90, show: 'SEN OLSAN NE YAPARDIN?', red: 'NE YAPARDIN', cap: 'Örnek soru.', fx: 'toz'},
    {from: 90, frames: 90, show: 'HAYIR', big: true, cap: 'Örnek cevap.', fx: 'toz'},
  ],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="NeYapardin"
    component={Short}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={ornek.totalFrames}
    defaultProps={ornek}
    calculateMetadata={({props}) => ({durationInFrames: props.totalFrames})}
  />
);
