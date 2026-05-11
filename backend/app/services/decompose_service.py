from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
import json

from ..models import Item, DecomposeLog
from ..redis_client import redis_client


QUALITY_MATERIAL_MAP = {
    "common": "强化石(普通)",
    "uncommon": "强化石(优秀)",
    "rare": "强化石(稀有)",
    "epic": "强化石(史诗)",
    "legendary": "强化石(传说)"
}


TYPE_QUALITY_MAP = {
    "武器": 3,
    "护甲": 2,
    "饰品": 1,
    "头盔": 2,
    "鞋子": 1,
    "戒指": 2,
    "项链": 2,
    "盾牌": 3
}


def get_quality_by_type(item_type: str) -> str:
    base_quality = TYPE_QUALITY_MAP.get(item_type, 1)
    if base_quality == 1:
        return "common"
    elif base_quality == 2:
        return "uncommon"
    elif base_quality == 3:
        return "rare"
    return "common"


def calculate_materials(item: Item) -> Dict[str, int]:
    quality = get_quality_by_type(item.type)
    material_name = QUALITY_MATERIAL_MAP.get(quality, "强化石(普通)")
    
    base_amount = 1
    level_bonus = item.level // 10
    refine_bonus = item.refine_value // 5
    total_amount = base_amount + level_bonus + refine_bonus
    
    return {material_name: total_amount}


def decompose_items(db: Session, item_ids: List[int], user_id: int) -> Tuple[Dict[str, int], int, List[Dict]]:
    total_materials: Dict[str, int] = {}
    decomposed_count = 0
    log_entries = []
    
    items = db.query(Item).filter(Item.id.in_(item_ids)).all()
    
    for item in items:
        materials = calculate_materials(item)
        
        for material, quantity in materials.items():
            redis_client.add_material(user_id, material, quantity)
            total_materials[material] = total_materials.get(material, 0) + quantity
        
        log_entry = {
            "user_id": user_id,
            "item_id": item.id,
            "item_type": item.type,
            "item_level": item.level,
            "refine_value": item.refine_value,
            "materials_gained": json.dumps(materials, ensure_ascii=False)
        }
        log_entries.append(log_entry)
        
        db.delete(item)
        decomposed_count += 1
    
    db.commit()
    
    return total_materials, decomposed_count, log_entries


def get_user_items(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Item).offset(skip).limit(limit).all()


def get_item_by_id(db: Session, item_id: int):
    return db.query(Item).filter(Item.id == item_id).first()


def create_test_item(db: Session, type: str, level: int, refine_value: int = 0):
    item = Item(type=type, level=level, refine_value=refine_value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
