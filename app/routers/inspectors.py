from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.inspector import Inspector
from app.schemas import InspectorCreate, InspectorUpdate

router = APIRouter(prefix="/api/inspectors", tags=["inspectors"])


@router.get("/")
def list_inspectors(db: Session = Depends(get_db)):
    return db.query(Inspector).order_by(Inspector.id.desc()).all()


@router.post("/")
def create_inspector(data: InspectorCreate, db: Session = Depends(get_db)):
    insp = Inspector(**data.model_dump())
    db.add(insp)
    db.commit()
    db.refresh(insp)
    return insp


@router.get("/{inspector_id}")
def get_inspector(inspector_id: int, db: Session = Depends(get_db)):
    insp = db.query(Inspector).get(inspector_id)
    if not insp:
        raise HTTPException(404, "验货员不存在")
    return insp


@router.put("/{inspector_id}")
def update_inspector(inspector_id: int, data: InspectorUpdate, db: Session = Depends(get_db)):
    insp = db.query(Inspector).get(inspector_id)
    if not insp:
        raise HTTPException(404, "验货员不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        if hasattr(insp, k):
            setattr(insp, k, v)
    db.commit()
    return insp


@router.delete("/{inspector_id}")
def delete_inspector(inspector_id: int, db: Session = Depends(get_db)):
    insp = db.query(Inspector).get(inspector_id)
    if not insp:
        raise HTTPException(404, "验货员不存在")
    db.delete(insp)
    db.commit()
    return {"ok": True}
