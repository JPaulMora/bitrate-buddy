/** Client-side limits before sending frames to the API (mirrors backend). */

const MAX_B64_CHARS = 14_000_000;

export function assertSafeFramePayload(base64: string, label: string): void {
  if (!base64) {
    throw new Error(`${label}: empty image`);
  }
  if (base64.length > MAX_B64_CHARS) {
    throw new Error(
      `${label}: image too large to send (max ~10 MB). Capture at a lower resolution.`
    );
  }
}
