<script lang="ts">
  type Props = {
    label: string;
    src: string | null;
    videoEl?: HTMLVideoElement | null;
    onFileSelect: (file: File | null) => void;
    onTimeUpdate?: (time: number) => void;
    onLoaded?: () => void;
  };

  let {
    label,
    src,
    videoEl = $bindable(null),
    onFileSelect,
    onTimeUpdate,
    onLoaded
  }: Props = $props();

  function handleFile(e: Event) {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0] ?? null;
    onFileSelect(file);
  }
</script>

<section class="pane">
  <header>
    <h2>{label}</h2>
    <label class="file-btn">
      Choose video
      <input type="file" accept="video/*" onchange={handleFile} />
    </label>
  </header>
  <div class="video-wrap">
    {#if src}
      <!-- svelte-ignore a11y_media_has_caption -->
      <video
        bind:this={videoEl}
        {src}
        preload="metadata"
        playsinline
        ontimeupdate={() => onTimeUpdate?.(videoEl?.currentTime ?? 0)}
        onloadedmetadata={onLoaded}
      ></video>
    {:else}
      <p class="placeholder">No video loaded</p>
    {/if}
  </div>
</section>

<style>
  .pane {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }

  h2 {
    margin: 0;
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--muted);
  }

  .file-btn {
    cursor: pointer;
    font-size: 0.85rem;
    padding: 0.35rem 0.65rem;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: var(--surface);
  }

  .file-btn input {
    display: none;
  }

  .video-wrap {
    aspect-ratio: 16 / 9;
    background: #000;
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }

  .placeholder {
    color: var(--muted);
    font-size: 0.9rem;
  }
</style>
