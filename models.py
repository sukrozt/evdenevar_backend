from sqlalchemy import Column, Float, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)       
    category = Column(String, index=True)
    brand = Column(String, index=True)
    amount = Column(Float, default=1.0)      
    unit = Column(String, default="adet")    
    is_available = Column(Boolean, default=True)
    best_before = Column(Date, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    room = relationship("Room", back_populates="items")

class Location(Base):
    __tablename__ = "locations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    
    rooms = relationship(
        "Room", back_populates="location", cascade="all, delete-orphan"
    )

class Room(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"))
    
    location = relationship("Location", back_populates="rooms")
    items = relationship("Item", back_populates="room", cascade="all, delete-orphan")
