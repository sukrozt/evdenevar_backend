from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models
from database import engine
from routers import items, locations, rooms

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Evde Ne Var API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def ana_sayfa():
    return {"msg": "Evde Ne Var backend"}

app.include_router(items.router)
app.include_router(locations.router)
app.include_router(rooms.router)