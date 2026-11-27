from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Car Spotter Log API", lifespan=lifespan)


@app.post(
    "/sightings",
    response_model=schemas.CarSightingRead,
    status_code=status.HTTP_201_CREATED,
)
def create_sighting(
    sighting: schemas.CarSightingCreate,
    db: Session = Depends(get_db),
):
    db_sighting = models.CarSighting(**sighting.model_dump())
    db.add(db_sighting)
    db.commit()
    db.refresh(db_sighting)
    return db_sighting


@app.get("/sightings", response_model=list[schemas.CarSightingRead])
def read_sightings(db: Session = Depends(get_db)):
    return db.query(models.CarSighting).order_by(models.CarSighting.id).all()


@app.get("/sightings/{sighting_id}", response_model=schemas.CarSightingRead)
def read_sighting(sighting_id: int, db: Session = Depends(get_db)):
    sighting = (
        db.query(models.CarSighting)
        .filter(models.CarSighting.id == sighting_id)
        .first()
    )
    if sighting is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sighting not found",
        )
    return sighting


@app.put("/sightings/{sighting_id}", response_model=schemas.CarSightingRead)
def update_sighting(
    sighting_id: int,
    sighting: schemas.CarSightingUpdate,
    db: Session = Depends(get_db),
):
    db_sighting = (
        db.query(models.CarSighting)
        .filter(models.CarSighting.id == sighting_id)
        .first()
    )
    if db_sighting is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sighting not found",
        )

    for field, value in sighting.model_dump().items():
        setattr(db_sighting, field, value)
    db.commit()
    db.refresh(db_sighting)
    return db_sighting


@app.delete("/sightings/{sighting_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sighting(sighting_id: int, db: Session = Depends(get_db)):
    sighting = (
        db.query(models.CarSighting)
        .filter(models.CarSighting.id == sighting_id)
        .first()
    )
    if sighting is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sighting not found",
        )

    db.delete(sighting)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
