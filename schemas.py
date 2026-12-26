from datetime import date
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

# Validation lives on the *Create schemas only, so rows that were stored before
# these rules existed can still be read back.
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

# Keep in sync with ItemCategory in the Flutter app.
Category = Literal["food", "cleaning", "medicine", "office", "electronics", "other"]

class ItemBase(BaseModel):
    name: str
    category: Optional[str] = None
    brand: Optional[str] = None
    amount: float = 1.0
    unit: str = "adet"
    is_available: bool = True
    best_before: Optional[date] = None
    room_id: Optional[int] = None

class ItemCreate(ItemBase):
    name: Name
    category: Optional[Category] = None
    amount: float = Field(default=1.0, ge=0, allow_inf_nan=False)

class AmountChange(BaseModel):
    delta: float = Field(allow_inf_nan=False)

class Item(ItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int

class RoomBase(BaseModel):
    name: str

class RoomCreate(RoomBase):
    name: Name

class Room(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    # Rooms orphaned by the old location delete have no location.
    location_id: Optional[int] = None

class LocationBase(BaseModel):
    name: str

class LocationCreate(LocationBase):
    name: Name

class Location(LocationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rooms: list[Room] = []
