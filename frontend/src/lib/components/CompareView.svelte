<script lang="ts">
  type Props = {
    previewUrl: string | null;
    loading?: boolean;
  };

  let { previewUrl, loading = false }: Props = $props();
</script>

<div class="compare-view checkerboard">
  {#if loading}
    <p class="status">Rendering…</p>
  {:else if previewUrl}
    <img src={previewUrl} alt="Comparison preview" />
  {:else}
    <p class="status">Capture frames to compare</p>
  {/if}
</div>

<style>
  .compare-view {
    flex: 1;
    min-height: 240px;
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .checkerboard {
    background-color: #1a1d24;
    background-image:
      linear-gradient(45deg, #252830 25%, transparent 25%),
      linear-gradient(-45deg, #252830 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #252830 75%),
      linear-gradient(-45deg, transparent 75%, #252830 75%);
    background-size: 16px 16px;
    background-position:
      0 0,
      0 8px,
      8px -8px,
      -8px 0;
  }

  img {
    max-width: 100%;
    max-height: 480px;
    object-fit: contain;
  }

  .status {
    color: var(--muted);
    font-size: 0.9rem;
    margin: 0;
  }
</style>
