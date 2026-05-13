from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import relationship
from app.database import Base


class Inspection(Base):
    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    inspector_id = Column(Integer, ForeignKey("inspectors.id"))
    report_no = Column(String(100))
    inspection_date = Column(String(30))
    region = Column(String(50))
    manufacturer = Column(String(50))
    po_no = Column(String(100))
    production_lot = Column(String(100))
    product_code = Column(String(50))
    product_name = Column(String(100))
    product_category = Column(String(50), default="冰箱")
    order_qty = Column(Float)
    completed_qty = Column(Float)
    sample_qty = Column(Float)
    cr_aql = Column(String(10), default="0")
    ma_aql = Column(String(10), default="1.0")
    mi_aql = Column(String(10), default="2.5")
    status = Column(String(20), default="draft")
    created_at = Column(DateTime, default=func.now())

    inspector = relationship("Inspector")
    items = relationship("InspectionItem", back_populates="inspection", cascade="all, delete-orphan")
    key_parts = relationship("KeyPart", back_populates="inspection", cascade="all, delete-orphan")
    temp_records = relationship("TemperatureRecord", back_populates="inspection", cascade="all, delete-orphan")


class InspectionItem(Base):
    __tablename__ = "inspection_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id"))
    category = Column(String(50))
    item_name = Column(String(200))
    standard_value = Column(Text)
    actual_result = Column(Text)
    result_photo_path = Column(String(500))
    defect_photo_path = Column(String(500))
    result = Column(String(10))
    sort_order = Column(Integer, default=0)

    inspection = relationship("Inspection", back_populates="items")


class KeyPart(Base):
    __tablename__ = "key_parts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id"))
    part_position = Column(String(200))
    part_name = Column(String(200))
    part_spec = Column(Text)
    supplier = Column(String(200))
    sample_photo_path = Column(String(500))
    production_photo_path = Column(String(500))
    confirm_date = Column(String(30))
    result = Column(String(10))
    sort_order = Column(Integer, default=0)

    inspection = relationship("Inspection", back_populates="key_parts")


class TemperatureRecord(Base):
    __tablename__ = "temperature_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id"))
    serial_no = Column(String(50))
    fridge_temp = Column(String(20))
    freezer_temp = Column(String(20))
    gear_position = Column(String(20))
    notes = Column(Text)

    inspection = relationship("Inspection", back_populates="temp_records")
