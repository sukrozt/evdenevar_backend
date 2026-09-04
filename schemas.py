from pydantic import BaseModel
from typing import Optional
from datetime import date

class ItemBase(BaseModel):
    name: str
    category: Optional[str] = None      
    brand: Optional[str] = None
    amount: float = 1.0                 
    unit: str = "adet"
    is_available: bool = False
    best_before: Optional[date] = None
    room_id: Optional[int] = None


class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: int

    class Config:
        from_attributes = True

class RoomBase(BaseModel):
    name: str

class RoomCreate(RoomBase):
    pass

class Room(RoomBase):
    id: int
    location_id: int
    class Config:
        from_attributes = True

class LocationBase(BaseModel):
    name: str

class LocationCreate(LocationBase):
    pass

class Location(LocationBase):
    id: int
    rooms: list[Room] = []
    class Config:
        from_attributes = True