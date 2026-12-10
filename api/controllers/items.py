from fastapi import Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from database import get_db
from models import Item
from services import items
from views.item import ItemInput

def find(db: Session, item_id: int):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(404, "Item not found")
    return item

def index(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    return items.list_items(db, offset, limit)

def show(item_id: int, db: Session = Depends(get_db)):
    return find(db, item_id)

def create(body: ItemInput, db: Session = Depends(get_db)):
    return items.save_item(db, body.name)

def update(item_id: int, body: ItemInput, db: Session = Depends(get_db)):
    return items.save_item(db, body.name, find(db, item_id))

def destroy(item_id: int, db: Session = Depends(get_db)):
    items.delete_item(db, find(db, item_id))
    return Response(status_code=204)
