from sqlalchemy import Column, Integer, String, DateTime, func
from app.database import Base


class Inspector(Base):
    __tablename__ = "inspectors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    employee_no = Column(String(50))
    phone = Column(String(30))
    email = Column(String(100))
    created_at = Column(DateTime, default=func.now())
