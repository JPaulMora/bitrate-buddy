# Bitrate Buddy

Compare your **source** video with a **compressed export**—side by side, frame by frame. Capture stills at the same timestamp, overlay them, or run a pixel diff to spot compression artifacts.

Videos stay in your browser. Only captured PNG frames are sent to the API when you run **Advanced diff**.

## Prerequisites

- Node.js 20+
- Python 3.11+
- Python venv + pip (or [uv](https://docs.astral.sh/uv/) if you prefer)

## Quick start

```bash
# Install dependencies
npm install
npm run install:all

# Run both services (frontend :5173, API :8000)
npm run dev
```

Or use two terminals:

```bash
# Terminal 1 — API
cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

# Terminal 2 — UI
cd frontend && npm run dev
```

Open http://localhost:5173

## Usage

1. Load **Source** and **Compressed export** (e.g. your HandBrake output).
2. Use the shared scrubber and play/pause to align the same moment in both clips.
3. Click **Capture frame** to grab stills from both players.
4. Switch compare modes:
   - **Side by side** — frames placed next to each other
   - **Overlay** — stack with adjustable opacity on B
   - **Abs diff** — per-channel absolute difference with gain
5. **Run server diff** for OpenCV heatmaps plus MSE / SSIM metrics.

## API

| Method | Path        | Description                          |
|--------|-------------|--------------------------------------|
| GET    | `/health`   | Health check                         |
| POST   | `/api/diff` | Body: `{ image_a, image_b, mode }`   |

`mode`: `absdiff` (heatmap) or `ssim_map` (disparity map).

## Tests

```bash
npm run test
# or: cd backend && .venv/bin/pytest -q
```

## Security (image uploads)

Only **captured PNG frames** are sent to `/api/diff`, not full videos. The API enforces:

- Max payload size (~10 MB decoded per image)
- Valid base64 and image magic bytes (PNG / JPEG / WebP)
- Max dimensions (4096×4096) after decode

The frontend rejects oversized payloads before `fetch`.

## GitHub

After cloning, create the remote repo and push:

```bash
# With GitHub CLI (brew install gh && gh auth login)
gh repo create bitrate-buddy --public --source=. --remote=origin --push

# Or manually: create an empty repo on GitHub, then:
git remote add origin git@github.com:YOUR_USER/bitrate-buddy.git
git push -u origin main
```

## Project layout

```
frontend/   SvelteKit UI
backend/    FastAPI + OpenCV
```
