from sqlalchemy import Column, Integer, String, JSON, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class UseCase(Base):
    __tablename__ = "usecases"
    id            = Column(Integer, primary_key=True, index=True)
    title         = Column(String, nullable=False)
    description   = Column(String, default="")
    business_fn   = Column(String, default="")
    oracle_module  = Column(String, default="")
    raw_input     = Column(Text, default="")
    status        = Column(String, default="active")
    current_gate  = Column(Integer, default=1)
    created_at    = Column(DateTime, default=datetime.utcnow)
    gates = relationship("GateData", back_populates="usecase", cascade="all, delete")

class GateData(Base):
    __tablename__ = "gate_data"
    id          = Column(Integer, primary_key=True, index=True)
    usecase_id  = Column(Integer, ForeignKey("usecases.id"))
    gate_num    = Column(Integer, nullable=False)
    data        = Column(JSON, default={})
    completed   = Column(Boolean, default=False)
    usecase = relationship("UseCase", back_populates="gates")
