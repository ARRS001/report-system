import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.template import ReportTemplate
from app.config import TEMPLATE_DIR, UPLOAD_DIR

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("/")
def list_templates(db: Session = Depends(get_db)):
    db_templates = db.query(ReportTemplate).all()
    return db_templates


@router.post("/")
def create_template(data: dict, db: Session = Depends(get_db)):
    tmpl = ReportTemplate(**data)
    db.add(tmpl)
    db.commit()
    db.refresh(tmpl)
    return tmpl


@router.post("/upload")
async def upload_template(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    safe_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(TEMPLATE_DIR, safe_name)
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    return {"filename": file.filename, "path": file_path}


@router.get("/download/{template_id}")
def download_template(template_id: int, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse
    tmpl = db.query(ReportTemplate).get(template_id)
    if not tmpl or not os.path.exists(tmpl.template_file_path):
        raise HTTPException(404, "模板文件不存在")
    return FileResponse(tmpl.template_file_path, filename=os.path.basename(tmpl.template_file_path))


@router.delete("/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    tmpl = db.query(ReportTemplate).get(template_id)
    if not tmpl:
        raise HTTPException(404, "模板不存在")
    if os.path.exists(tmpl.template_file_path):
        os.remove(tmpl.template_file_path)
    db.delete(tmpl)
    db.commit()
    return {"ok": True}


from fastapi import HTTPException
