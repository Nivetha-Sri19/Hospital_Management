from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentBase(BaseModel):
    description: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    patient_id: int
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    uploaded_at: datetime

    class Config:
        from_attributes = True
