from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Item

def list_items(db: Session, offset: int, limit: int):
    return db.scalars(select(Item).order_by(Item.id.desc()).offset(offset).limit(limit)).all()

def save_item(db: Session, name: str, item: Item | None = None):
    item = item or Item()
    item.name = name
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def delete_item(db: Session, item: Item):
    db.delete(item)
    db.commit()
