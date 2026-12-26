from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"]
)

@router.get("/{room_id}/items/", response_model=list[schemas.Item])
def read_items_in_room(room_id: int, db: Session = Depends(get_db)):
    if db.get(models.Room, room_id) is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return db.query(models.Item).filter(models.Item.room_id == room_id).all()

@router.delete("/{room_id}/", response_model=schemas.Room)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if db_room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    deleted = schemas.Room.model_validate(db_room)
    db.delete(db_room)
    db.commit()
    return deleted

@router.put("/{room_id}/", response_model=schemas.Room)
def update_room(room_id: int, room: schemas.RoomCreate, db: Session = Depends(get_db)):
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if db_room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    for key, value in room.model_dump().items():
        setattr(db_room, key, value)
    db.commit()
    db.refresh(db_room)
    return db_room
