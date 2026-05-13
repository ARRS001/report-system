import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.inspection import Inspection
from app.services.report_engine import ReportEngine

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/generate/{inspection_id}")
def generate_report(inspection_id: int, db: Session = Depends(get_db)):
    insp = db.query(Inspection).options(
        joinedload(Inspection.items),
        joinedload(Inspection.key_parts),
        joinedload(Inspection.temp_records),
        joinedload(Inspection.inspector),
    ).get(inspection_id)
    if not insp:
        raise HTTPException(404, "验货记录不存在")

    engine = ReportEngine()
    output_path = engine.generate(insp)
    insp.status = "completed"
    db.commit()
    return {"path": output_path, "filename": os.path.basename(output_path)}


@router.get("/download/{inspection_id}")
def download_report(inspection_id: int, db: Session = Depends(get_db)):
    insp = db.query(Inspection).get(inspection_id)
    if not insp:
        raise HTTPException(404, "验货记录不存在")

    engine = ReportEngine()
    output_path = engine.generate(insp)

    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=os.path.basename(output_path),
    )
