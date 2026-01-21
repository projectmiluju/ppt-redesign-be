import os
import uuid
from fastapi import APIRouter, File, UploadFile, HTTPException

from app.core.config import settings
from app.services.ppt_parser import parse_ppt

router = APIRouter()

def _estimate_density(lines: list[str]) -> str:
    # 아주 단순한 MVP 기준: 글자수로 밀도 판정
    total = sum(len(x) for x in lines)
    if total < 200:
        return "low"
    if total < 600:
        return "medium"
    return "high"

@router.post("/preview")
async def preview(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".pptx",)):
        raise HTTPException(status_code=400, detail="pptx 파일만 업로드할 수 있어요.")

    # 사이즈 제한(헤더 기반, 완벽하진 않음)
    # 완전한 제한은 스트리밍으로 직접 읽으며 체크해야 하는데 MVP에선 여기까지만.
    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"파일이 너무 커요. 최대 {settings.max_upload_mb}MB")

    os.makedirs("uploads", exist_ok=True)
    temp_path = f"uploads/{uuid.uuid4()}.pptx"
    with open(temp_path, "wb") as f:
        f.write(content)

    try:
        slides = parse_ppt(temp_path)
        blocks = []
        for s in slides:
            density = _estimate_density([*(s["body"] or []), *( [s["title"]] if s["title"] else [] )])
            blocks.append({**s, "text_density": density})
        return {"slides": blocks}
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass
