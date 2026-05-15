import type { ServerDiffResult } from './types';
import { assertSafeFramePayload } from './validate-frame';

export type DiffMode = 'absdiff' | 'ssim_map';

export async function runServerDiff(
  imageABase64: string,
  imageBBase64: string,
  mode: DiffMode = 'absdiff'
): Promise<ServerDiffResult> {
  assertSafeFramePayload(imageABase64, 'Frame A');
  assertSafeFramePayload(imageBBase64, 'Frame B');

  const res = await fetch('/api/diff', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      image_a: imageABase64,
      image_b: imageBBase64,
      mode
    })
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    const detail =
      typeof err === 'object' && err && 'detail' in err
        ? String((err as { detail: unknown }).detail)
        : res.statusText;
    throw new Error(detail || 'Server diff failed');
  }

  return res.json();
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch('/health');
    const data = await res.json();
    return data?.ok === true;
  } catch {
    return false;
  }
}
