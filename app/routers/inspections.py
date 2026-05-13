from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.inspection import Inspection, InspectionItem, KeyPart, TemperatureRecord
from app.schemas import InspectionCreate, InspectionUpdate

router = APIRouter(prefix="/api/inspections", tags=["inspections"])


@router.get("/")
def list_inspections(db: Session = Depends(get_db)):
    return db.query(Inspection).order_by(Inspection.id.desc()).all()


@router.post("/")
def create_inspection(data: InspectionCreate, db: Session = Depends(get_db)):
    d = data.model_dump()
    items_data = d.pop("items", [])
    key_parts_data = d.pop("key_parts", [])
    temp_records_data = d.pop("temp_records", [])

    insp = Inspection(**d)
    db.add(insp)
    db.flush()

    for i, item in enumerate(items_data):
        item["sort_order"] = i
        db.add(InspectionItem(inspection_id=insp.id, **item))
    for i, part in enumerate(key_parts_data):
        part["sort_order"] = i
        db.add(KeyPart(inspection_id=insp.id, **part))
    for rec in temp_records_data:
        db.add(TemperatureRecord(inspection_id=insp.id, **rec))

    db.commit()
    return _inspection_detail(insp.id, db)


@router.get("/{inspection_id}")
def get_inspection(inspection_id: int, db: Session = Depends(get_db)):
    return _inspection_detail(inspection_id, db)


@router.put("/{inspection_id}")
def update_inspection(inspection_id: int, data: InspectionUpdate, db: Session = Depends(get_db)):
    insp = db.query(Inspection).get(inspection_id)
    if not insp:
        raise HTTPException(404, "验货记录不存在")

    d = data.model_dump(exclude_unset=True)
    items_data = d.pop("items", None)
    key_parts_data = d.pop("key_parts", None)
    temp_records_data = d.pop("temp_records", None)

    for k, v in d.items():
        if hasattr(insp, k):
            setattr(insp, k, v)

    if items_data is not None:
        db.query(InspectionItem).filter_by(inspection_id=inspection_id).delete()
        for i, item in enumerate(items_data):
            item["sort_order"] = i
            db.add(InspectionItem(inspection_id=inspection_id, **item))

    if key_parts_data is not None:
        db.query(KeyPart).filter_by(inspection_id=inspection_id).delete()
        for i, part in enumerate(key_parts_data):
            part["sort_order"] = i
            db.add(KeyPart(inspection_id=inspection_id, **part))

    if temp_records_data is not None:
        db.query(TemperatureRecord).filter_by(inspection_id=inspection_id).delete()
        for rec in temp_records_data:
            db.add(TemperatureRecord(inspection_id=inspection_id, **rec))

    db.commit()
    return _inspection_detail(inspection_id, db)


@router.delete("/{inspection_id}")
def delete_inspection(inspection_id: int, db: Session = Depends(get_db)):
    insp = db.query(Inspection).get(inspection_id)
    if not insp:
        raise HTTPException(404, "验货记录不存在")
    db.delete(insp)
    db.commit()
    return {"ok": True}


def _inspection_detail(inspection_id: int, db: Session):
    insp = db.query(Inspection).options(
        joinedload(Inspection.items),
        joinedload(Inspection.key_parts),
        joinedload(Inspection.temp_records),
        joinedload(Inspection.inspector),
    ).get(inspection_id)
    if not insp:
        raise HTTPException(404, "验货记录不存在")
    return insp
