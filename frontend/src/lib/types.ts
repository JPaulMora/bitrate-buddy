export type CompareMode = 'sideBySide' | 'overlay' | 'absDiff';

export type CapturedFrame = {
  dataUrl: string;
  width: number;
  height: number;
};

export type ServerDiffResult = {
  image: string;
  mse: number;
  ssim: number;
};
