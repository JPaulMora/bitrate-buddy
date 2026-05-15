<script lang="ts">
  import { onDestroy } from 'svelte';
  import VideoPane from '$lib/components/VideoPane.svelte';
  import CompareView from '$lib/components/CompareView.svelte';
  import { captureFrameFromVideo, dataUrlToBase64 } from '$lib/frame-capture';
  import {
    renderSideBySide,
    renderOverlay,
    renderAbsDiff,
    downloadDataUrl
  } from '$lib/client-diff';
  import { runServerDiff, checkHealth, type DiffMode } from '$lib/api';
  import type { CapturedFrame, CompareMode } from '$lib/types';

  const FRAME_STEP = 1 / 30;

  let videoA: HTMLVideoElement | null = $state(null);
  let videoB: HTMLVideoElement | null = $state(null);
  let srcA = $state<string | null>(null);
  let srcB = $state<string | null>(null);
  let duration = $state(0);
  let currentTime = $state(0);
  let playing = $state(false);
  let seeking = $state(false);

  let frameA = $state<CapturedFrame | null>(null);
  let frameB = $state<CapturedFrame | null>(null);
  let compareMode = $state<CompareMode>('sideBySide');
  let overlayOpacity = $state(0.5);
  let diffGain = $state(2);
  let previewUrl = $state<string | null>(null);
  let previewLoading = $state(false);

  let serverMode = $state<DiffMode>('absdiff');
  let serverResult = $state<{ image: string; mse: number; ssim: number } | null>(null);
  let serverLoading = $state(false);
  let serverError = $state<string | null>(null);
  let apiOnline = $state<boolean | null>(null);

  $effect(() => {
    checkHealth().then((ok) => {
      apiOnline = ok;
    });
  });

  $effect(() => {
    if (!frameA || !frameB) {
      previewUrl = null;
      return;
    }

    previewLoading = true;
    const mode = compareMode;
    const opacity = overlayOpacity;
    const gain = diffGain;

    const run = async () => {
      try {
        if (mode === 'sideBySide') {
          previewUrl = await renderSideBySide(frameA!, frameB!);
        } else if (mode === 'overlay') {
          previewUrl = await renderOverlay(frameA!, frameB!, opacity);
        } else {
          previewUrl = await renderAbsDiff(frameA!, frameB!, gain);
        }
      } finally {
        previewLoading = false;
      }
    };

    void run();
  });

  function revokeUrl(url: string | null) {
    if (url) URL.revokeObjectURL(url);
  }

  function setVideoFile(which: 'a' | 'b', file: File | null) {
    const url = file ? URL.createObjectURL(file) : null;
    if (which === 'a') {
      revokeUrl(srcA);
      srcA = url;
    } else {
      revokeUrl(srcB);
      srcB = url;
    }
    updateDuration();
  }

  function updateDuration() {
    const dA = videoA?.duration ?? 0;
    const dB = videoB?.duration ?? 0;
    const max = Math.max(dA, dB);
    duration = Number.isFinite(max) ? max : 0;
  }

  function syncTime(t: number) {
    seeking = true;
    currentTime = t;
    if (videoA) videoA.currentTime = t;
    if (videoB) videoB.currentTime = t;
    seeking = false;
  }

  function onScrub(e: Event) {
    const v = Number((e.target as HTMLInputElement).value);
    syncTime(v);
  }

  function togglePlay() {
    if (!videoA && !videoB) return;
    if (playing) {
      videoA?.pause();
      videoB?.pause();
      playing = false;
    } else {
      videoA?.play();
      videoB?.play();
      playing = true;
    }
  }

  function stepFrame(delta: number) {
    syncTime(Math.max(0, Math.min(duration, currentTime + delta * FRAME_STEP)));
  }

  function onTimeUpdateFromVideo(t: number) {
    if (seeking) return;
    currentTime = t;
    if (videoA && videoB && Math.abs(videoA.currentTime - videoB.currentTime) > 0.05) {
      seeking = true;
      videoB.currentTime = videoA.currentTime;
      seeking = false;
    }
  }

  function captureFrames() {
    if (!videoA || !videoB) {
      alert('Load both videos first');
      return;
    }
    try {
      frameA = captureFrameFromVideo(videoA);
      frameB = captureFrameFromVideo(videoB);
      serverResult = null;
      serverError = null;
    } catch (e) {
      alert(e instanceof Error ? e.message : 'Capture failed');
    }
  }

  async function runAdvancedDiff() {
    if (!frameA || !frameB) {
      alert('Capture frames first');
      return;
    }
    serverLoading = true;
    serverError = null;
    try {
      const result = await runServerDiff(
        dataUrlToBase64(frameA.dataUrl),
        dataUrlToBase64(frameB.dataUrl),
        serverMode
      );
      serverResult = {
        image: `data:image/png;base64,${result.image}`,
        mse: result.mse,
        ssim: result.ssim
      };
    } catch (e) {
      serverError = e instanceof Error ? e.message : 'Server diff failed';
      serverResult = null;
    } finally {
      serverLoading = false;
    }
  }

  function downloadPreview() {
    if (!previewUrl) return;
    downloadDataUrl(previewUrl, `compare-${compareMode}.png`);
  }

  function downloadServerResult() {
    if (!serverResult) return;
    downloadDataUrl(serverResult.image, `server-diff-${serverMode}.png`);
  }

  onDestroy(() => {
    revokeUrl(srcA);
    revokeUrl(srcB);
  });
</script>

<main>
  <header class="app-header">
    <h1>Bitrate Buddy</h1>
    <span class="api-status" class:online={apiOnline === true} class:offline={apiOnline === false}>
      API {apiOnline === true ? 'online' : apiOnline === false ? 'offline' : '…'}
    </span>
  </header>

  <div class="players">
    <VideoPane
      label="Source"
      src={srcA}
      bind:videoEl={videoA}
      onFileSelect={(f) => setVideoFile('a', f)}
      onTimeUpdate={onTimeUpdateFromVideo}
      onLoaded={updateDuration}
    />
    <VideoPane
      label="Compressed export"
      src={srcB}
      bind:videoEl={videoB}
      onFileSelect={(f) => setVideoFile('b', f)}
      onLoaded={updateDuration}
    />
  </div>

  <section class="controls">
    <div class="transport">
      <button type="button" onclick={() => stepFrame(-1)} disabled={!duration}>−1 frame</button>
      <button type="button" class="primary" onclick={togglePlay} disabled={!srcA && !srcB}>
        {playing ? 'Pause' : 'Play'}
      </button>
      <button type="button" onclick={() => stepFrame(1)} disabled={!duration}>+1 frame</button>
      <button type="button" class="primary" onclick={captureFrames} disabled={!srcA || !srcB}>
        Capture frame
      </button>
    </div>
    <label class="scrub">
      <span>{currentTime.toFixed(2)}s / {duration.toFixed(2)}s</span>
      <input
        type="range"
        min="0"
        max={duration || 0}
        step="0.001"
        bind:value={currentTime}
        disabled={!duration}
        oninput={onScrub}
      />
    </label>
  </section>

  <section class="compare-panel">
    <div class="compare-toolbar">
      <div class="mode-group">
        <button
          type="button"
          class:active={compareMode === 'sideBySide'}
          onclick={() => (compareMode = 'sideBySide')}
        >
          Side by side
        </button>
        <button
          type="button"
          class:active={compareMode === 'overlay'}
          onclick={() => (compareMode = 'overlay')}
        >
          Overlay
        </button>
        <button
          type="button"
          class:active={compareMode === 'absDiff'}
          onclick={() => (compareMode = 'absDiff')}
        >
          Abs diff
        </button>
      </div>

      {#if compareMode === 'overlay'}
        <label>
          B opacity
          <input type="range" min="0" max="1" step="0.01" bind:value={overlayOpacity} />
        </label>
      {/if}

      {#if compareMode === 'absDiff'}
        <label>
          Gain
          <input type="range" min="1" max="8" step="0.5" bind:value={diffGain} />
        </label>
      {/if}

      <button type="button" onclick={downloadPreview} disabled={!previewUrl}>
        Download preview
      </button>
    </div>

    <CompareView previewUrl={previewUrl} loading={previewLoading} />
  </section>

  <section class="server-panel">
    <h2>Advanced diff (OpenCV)</h2>
    <div class="server-toolbar">
      <select bind:value={serverMode}>
        <option value="absdiff">Absolute diff (heatmap)</option>
        <option value="ssim_map">SSIM disparity map</option>
      </select>
      <button
        type="button"
        class="primary"
        onclick={runAdvancedDiff}
        disabled={!frameA || !frameB || serverLoading}
      >
        {serverLoading ? 'Running…' : 'Run server diff'}
      </button>
      <button type="button" onclick={downloadServerResult} disabled={!serverResult}>
        Download result
      </button>
    </div>

    {#if serverError}
      <p class="error">{serverError}</p>
    {/if}

    {#if serverResult}
      <p class="metrics">
        MSE: <strong>{serverResult.mse.toFixed(2)}</strong>
        · SSIM: <strong>{serverResult.ssim.toFixed(4)}</strong>
        <span class="hint">(1.0 = identical)</span>
      </p>
      <div class="server-result">
        <img src={serverResult.image} alt="Server diff result" />
      </div>
    {/if}
  </section>
</main>

<style>
  main {
    max-width: 1200px;
    margin: 0 auto;
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .app-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 1rem;
  }

  h1 {
    margin: 0;
    font-size: 1.35rem;
    font-weight: 700;
  }

  .api-status {
    font-size: 0.8rem;
    color: var(--muted);
  }

  .api-status.online {
    color: #81c995;
  }

  .api-status.offline {
    color: var(--danger);
  }

  .players {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
  }

  .controls {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    padding: 1rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
  }

  .transport {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  .scrub {
    display: flex;
    flex-direction: column;
    gap: 0.35rem;
    font-size: 0.85rem;
    color: var(--muted);
  }

  .scrub input {
    width: 100%;
  }

  .compare-panel,
  .server-panel {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    padding: 1rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
  }

  .server-panel h2 {
    margin: 0;
    font-size: 1rem;
  }

  .compare-toolbar,
  .server-toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem;
  }

  .mode-group {
    display: flex;
    gap: 0.35rem;
  }

  button.active {
    border-color: var(--accent);
    color: var(--accent-hover);
  }

  label {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.85rem;
    color: var(--muted);
  }

  select {
    background: var(--bg);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.4rem 0.6rem;
  }

  .metrics {
    margin: 0;
    font-size: 0.9rem;
    color: var(--muted);
  }

  .hint {
    opacity: 0.8;
  }

  .error {
    margin: 0;
    color: var(--danger);
    font-size: 0.9rem;
  }

  .server-result {
    display: flex;
    justify-content: center;
    background: #000;
    border-radius: 8px;
    padding: 0.5rem;
  }

  .server-result img {
    max-width: 100%;
    max-height: 400px;
    object-fit: contain;
  }
</style>
