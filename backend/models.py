from sqlalchemy import Column, Date, Integer, String

from .database import Base


class CarSighting(Base):
    __tablename__ = "sightings"

    id = Column(Integer, primary_key=True, index=True)
    make = Column(String, nullable=False)
    model = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    color = Column(String, nullable=False)
    location = Column(String, nullable=False)
    date_spotted = Column(Date, nullable=False)
    notes = Column(String, nullable=True)
