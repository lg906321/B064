from sqlalchemy import Column, Integer, String, DateTime, func
from .database import Base


class Item(Base):
    __tablename__ = "items"
    
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)
    level = Column(Integer, nullable=False)
    refine_value = Column(Integer, nullable=False, default=0)
    
    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "level": self.level,
            "refine_value": self.refine_value
        }


class DecomposeLog(Base):
    __tablename__ = "decompose_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    item_id = Column(Integer, nullable=False)
    item_type = Column(String(50), nullable=False)
    item_level = Column(Integer, nullable=False)
    refine_value = Column(Integer, nullable=False, default=0)
    materials_gained = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=func.now())
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "item_id": self.item_id,
            "item_type": self.item_type,
            "item_level": self.item_level,
            "refine_value": self.refine_value,
            "materials_gained": self.materials_gained,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
