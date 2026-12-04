import {Config} from '@remotion/cli/config';

// Three.js (WebGL) başsız Chromium'da: Mac'te "angle", GPU'suz bulut sunucusunda "swangle".
Config.setChromiumOpenGlRenderer('angle');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setConcurrency(null);
