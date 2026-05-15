from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NaturalLanguageRequest(BaseModel):
    text: str

class UseCaseUpdate(BaseModel):
    title:         Optional[str] = None
    description:   Optional[str] = None
    business_fn:   Optional[str] = None
    oracle_module: Optional[str] = None
    status:        Optional[str] = None
    current_gate:  Optional[int] = None

class GateDataCreate(BaseModel):
    data:      dict = {}
    completed: bool = False

class AIRequest(BaseModel):
    prompt: str
