from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from app.database import Base


class ReportTemplate(Base):
    __tablename__ = "report_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    product_category = Column(String(50))
    report_type = Column(String(50))
    template_file_path = Column(String(500))
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
