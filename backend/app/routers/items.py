from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict

from ..database import get_db
from ..schemas import (
    ItemResponse,
    DecomposeRequest,
    DecomposeResponse,
    DecomposeLogResponse
)
from ..services.decompose_service import (
    decompose_items,
    get_user_items,
    create_test_item
)
from ..models import DecomposeLog
from ..redis_client import redis_client

router = APIRouter(prefix="/api/item", tags=["items"])


@router.get("/list", response_model=List[ItemResponse])
def list_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = get_user_items(db, skip=skip, limit=limit)
    return items


@router.post("/decompose", response_model=DecomposeResponse)
def decompose_item(request: DecomposeRequest, db: Session = Depends(get_db)):
    if not request.item_ids:
        raise HTTPException(status_code=400, detail="请选择要分解的装备")
    
    materials, count, log_entries = decompose_items(
        db, 
        request.item_ids, 
        request.user_id
    )
    
    for entry in log_entries:
        log = DecomposeLog(**entry)
        db.add(log)
    db.commit()
    
    material_list = [f"{k} x{v}" for k, v in materials.items()]
    material_str = ", ".join(material_list)
    
    return DecomposeResponse(
        success=True,
        message=f"成功分解 {count} 件装备，获得：{material_str}" if material_str else "分解完成",
        materials=materials,
        decomposed_count=count
    )


@router.get("/materials/{user_id}")
def get_user_materials(user_id: int):
    materials = redis_client.get_user_materials(user_id)
    result = {k: int(v) for k, v in materials.items()}
    return {"user_id": user_id, "materials": result}


@router.get("/logs/{user_id}", response_model=List[DecomposeLogResponse])
def get_decompose_logs(user_id: int, db: Session = Depends(get_db)):
    logs = db.query(DecomposeLog).filter(
        DecomposeLog.user_id == user_id
    ).order_by(DecomposeLog.created_at.desc()).limit(50).all()
    return logs


@router.post("/test/create", response_model=List[ItemResponse])
def create_test_items(db: Session = Depends(get_db)):
    test_items = [
        ("武器", 50, 10),
        ("护甲", 40, 5),
        ("饰品", 30, 0),
        ("头盔", 35, 8),
        ("鞋子", 25, 3),
        ("戒指", 45, 12),
    ]
    
    created = []
    for item_type, level, refine in test_items:
        item = create_test_item(db, item_type, level, refine)
        created.append(item)
    
    return created
