from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)

def ensure_name_is_free(name: str, db: Session, exclude_id: int | None = None):
    existing = db.query(models.Location).filter(models.Location.name == name).first()
    if existing is not None and existing.id != exclude_id:
        raise HTTPException(status_code=409, detail="A location with this name already exists")

@router.post("/", response_model=schemas.Location)
def create_location(location: schemas.LocationCreate, db: Session = Depends(get_db)):
    ensure_name_is_free(location.name, db)
    db_location = models.Location(**location.model_dump())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location

@router.get("/", response_model=list[schemas.Location])
def read_locations(db: Session = Depends(get_db)):
    return db.query(models.Location).all()

@router.post("/{location_id}/rooms/", response_model=schemas.Room)
def create_room_for_location(location_id: int, room: schemas.RoomCreate, db: Session = Depends(get_db)):
    if db.get(models.Location, location_id) is None:
        raise HTTPException(status_code=404, detail="Location not found")
    db_room = models.Room(**room.model_dump(), location_id=location_id)
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room

@router.delete("/{location_id}/", response_model=schemas.Location)
def delete_location(location_id: int, db: Session = Depends(get_db)):
    db_location = db.query(models.Location).filter(models.Location.id == location_id).first()
    if db_location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    deleted = schemas.Location.model_validate(db_location)
    db.delete(db_location)
    db.commit()
    return deleted

@router.put("/{location_id}/", response_model=schemas.Location)
def update_location(location_id: int, location: schemas.LocationCreate, db: Session = Depends(get_db)):
    db_location = db.query(models.Location).filter(models.Location.id == location_id).first()
    if db_location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    ensure_name_is_free(location.name, db, exclude_id=location_id)
    for key, value in location.model_dump().items():
        setattr(db_location, key, value)
    db.commit()
    db.refresh(db_location)
    return db_location
