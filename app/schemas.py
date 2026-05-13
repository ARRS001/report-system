from pydantic import BaseModel
from typing import Optional, List


class InspectorCreate(BaseModel):
    name: str
    employee_no: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class InspectorUpdate(BaseModel):
    name: Optional[str] = None
    employee_no: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class InspectionItemData(BaseModel):
    category: Optional[str] = None
    item_name: Optional[str] = None
    standard_value: Optional[str] = None
    actual_result: Optional[str] = None
    result_photo_path: Optional[str] = None
    defect_photo_path: Optional[str] = None
    result: Optional[str] = None
    sort_order: Optional[int] = 0


class KeyPartData(BaseModel):
    part_position: Optional[str] = None
    part_name: Optional[str] = None
    part_spec: Optional[str] = None
    supplier: Optional[str] = None
    sample_photo_path: Optional[str] = None
    production_photo_path: Optional[str] = None
    confirm_date: Optional[str] = None
    result: Optional[str] = None
    sort_order: Optional[int] = 0


class TemperatureRecordData(BaseModel):
    serial_no: Optional[str] = None
    fridge_temp: Optional[str] = None
    freezer_temp: Optional[str] = None
    gear_position: Optional[str] = None
    notes: Optional[str] = None


class InspectionCreate(BaseModel):
    inspector_id: Optional[int] = None
    report_no: Optional[str] = None
    inspection_date: Optional[str] = None
    region: Optional[str] = None
    manufacturer: Optional[str] = None
    po_no: Optional[str] = None
    production_lot: Optional[str] = None
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    product_category: Optional[str] = "冰箱"
    order_qty: Optional[float] = None
    completed_qty: Optional[float] = None
    sample_qty: Optional[float] = None
    cr_aql: Optional[str] = "0"
    ma_aql: Optional[str] = "1.0"
    mi_aql: Optional[str] = "2.5"
    status: Optional[str] = "draft"
    items: Optional[List[InspectionItemData]] = []
    key_parts: Optional[List[KeyPartData]] = []
    temp_records: Optional[List[TemperatureRecordData]] = []


class InspectionUpdate(BaseModel):
    inspector_id: Optional[int] = None
    report_no: Optional[str] = None
    inspection_date: Optional[str] = None
    region: Optional[str] = None
    manufacturer: Optional[str] = None
    po_no: Optional[str] = None
    production_lot: Optional[str] = None
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    product_category: Optional[str] = None
    order_qty: Optional[float] = None
    completed_qty: Optional[float] = None
    sample_qty: Optional[float] = None
    cr_aql: Optional[str] = None
    ma_aql: Optional[str] = None
    mi_aql: Optional[str] = None
    status: Optional[str] = None
    items: Optional[List[InspectionItemData]] = None
    key_parts: Optional[List[KeyPartData]] = None
    temp_records: Optional[List[TemperatureRecordData]] = None
