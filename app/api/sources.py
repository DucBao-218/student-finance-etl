import csv
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from app.api.schemas import ErrorResponse, UploadResponse
from app.etl.extract import extract_payments, parse_students

router = APIRouter(tags=["Sources"])


@router.post("/uploads/students", status_code=201, response_model=UploadResponse, responses={
    413: {"model": ErrorResponse, "description": "CSV vượt giới hạn dung lượng."},
    422: {"model": ErrorResponse, "description": "Multipart, UTF-8 hoặc cấu trúc CSV không hợp lệ."},
})
async def upload_students(request: Request, file: UploadFile = File(...)):
    try:
        content = await file.read(request.app.state.settings.max_upload_bytes + 1)
    finally:
        await file.close()
    if len(content) > request.app.state.settings.max_upload_bytes:
        raise HTTPException(413, "CSV vượt quá giới hạn dung lượng.")
    try:
        records = parse_students(content)
    except (ValueError, UnicodeError, csv.Error) as exc:
        raise HTTPException(422, str(exc)) from exc
    upload_id = str(uuid4())
    directory = request.app.state.settings.storage_dir / "uploads"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{upload_id}.csv").write_bytes(content)
    return {"upload_id": upload_id, "rows": len(records), "preview": records[:10]}


@router.get("/sources/payments")
def preview_payments(request: Request):
    records = extract_payments(request.app.state.db.source)
    return {"rows": len(records), "preview": records[:20]}
