from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.diff import DiffMode, compare_images

app = FastAPI(title="Video Comparator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DiffRequest(BaseModel):
    image_a: str = Field(..., description="Base64 PNG of frame A")
    image_b: str = Field(..., description="Base64 PNG of frame B")
    mode: DiffMode = "absdiff"


class DiffResponse(BaseModel):
    image: str
    mse: float
    ssim: float


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/diff", response_model=DiffResponse)
def api_diff(body: DiffRequest):
    try:
        result = compare_images(body.image_a, body.image_b, body.mode)
        return DiffResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
