from pydantic import BaseModel
from typing import List, Dict, Optional


class ItemResponse(BaseModel):
    id: int
    type: str
    level: int
    refine_value: int
    
    class Config:
        from_attributes = True


class DecomposeRequest(BaseModel):
    item_ids: List[int]
    user_id: int


class MaterialGain(BaseModel):
    material: str
    quantity: int


class DecomposeResponse(BaseModel):
    success: bool
    message: str
    materials: Dict[str, int]
    decomposed_count: int


class DecomposeLogResponse(BaseModel):
    id: int
    user_id: int
    item_id: int
    item_type: str
    item_level: int
    refine_value: int
    materials_gained: str
    created_at: Optional[str] = None
    
    class Config:
        from_attributes = True
