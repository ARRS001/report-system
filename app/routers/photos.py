import os
import uuid
from datetime import datetime
from fastapi import APIRouter, UploadFile, File
from app.config import UPLOAD_DIR

router = APIRouter(prefix="/api/photos", tags=["photos"])


@router.post("/upload")
async def upload_photo(file: UploadFile = File(...)):
    """Upload a photo and return the saved path."""
    ext = os.path.splitext(file.filename)[1] or ".jpg"
    safe_name = f"{uuid.uuid4().hex}{ext}"
    date_dir = datetime.now().strftime("%Y%m%d")
    dir_path = os.path.join(UPLOAD_DIR, date_dir)
    os.makedirs(dir_path, exist_ok=True)
    file_path = os.path.join(dir_path, safe_name)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    from app.utils.photo import optimize_photo
    thumb_name = f"thumb_{safe_name}"
    thumb_path = os.path.join(dir_path, thumb_name)
    optimize_photo(file_path, thumb_path)

    return {
        "filename": file.filename,
        "path": file_path,
        "thumbnail": thumb_path,
        "url": f"/static/uploads/{date_dir}/{safe_name}",
    }
