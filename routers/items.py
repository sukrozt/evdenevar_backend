from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func, update
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/items",
    tags=["Items"]
)

def ensure_room_exists(room_id: int | None, db: Session):
    if room_id is not None and db.get(models.Room, room_id) is None:
        raise HTTPException(status_code=404, detail="Oda bulunamadı")

def item_values(item: schemas.ItemCreate) -> dict:
    values = item.model_dump()
    # The date belongs to what is at home; the next purchase gets its own.
    if not item.is_available or item.amount == 0:
        values["best_before"] = None
    return values

@router.post("/", response_model=schemas.Item)
def add_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    ensure_room_exists(item.room_id, db)
    new_item = models.Item(**item_values(item))
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@router.get("/", response_model=list[schemas.Item])
def list_items(db: Session = Depends(get_db)):
    return db.query(models.Item).all()

@router.delete("/{item_id}/", response_model=schemas.Item)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Eşya bulunamadı")
    deleted = schemas.Item.model_validate(db_item)
    db.delete(db_item)
    db.commit()
    return deleted

@router.post("/{item_id}/adjust/", response_model=schemas.Item)
def adjust_amount(item_id: int, change: schemas.AmountChange, db: Session = Depends(get_db)):
    """Adds to (or takes from) the stock; an item that reaches 0 is out of stock."""
    # Computed in the database so that quick repeated taps are all counted.
    in_stock = case(
        (models.Item.is_available.is_(True), func.coalesce(models.Item.amount, 0)), else_=0
    )
    wanted = func.round(in_stock + change.delta, 3)
    result = db.execute(
        update(models.Item)
        .where(models.Item.id == item_id)
        .values(
            amount=case((wanted > 0, wanted), else_=0),
            is_available=wanted > 0,
            best_before=case((wanted > 0, models.Item.best_before), else_=None),
        )
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Eşya bulunamadı")
    db.commit()
    return db.get(models.Item, item_id)

@router.put("/{item_id}/", response_model=schemas.Item)
def update_item(item_id: int, item: schemas.ItemCreate, db: Session = Depends(get_db)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Eşya bulunamadı")
    ensure_room_exists(item.room_id, db)
    for key, value in item_values(item).items():
        setattr(db_item, key, value)
    db.commit()
    db.refresh(db_item)
    return db_item
