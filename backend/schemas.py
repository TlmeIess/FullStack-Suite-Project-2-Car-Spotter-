from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class CarSightingBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    make: str = Field(min_length=1)
    model: str = Field(min_length=1)
    year: int = Field(gt=0)
    color: str = Field(min_length=1)
    location: str = Field(min_length=1)
    date_spotted: date
    notes: str | None = None


class CarSightingCreate(CarSightingBase):
    pass


class CarSightingUpdate(CarSightingBase):
    pass


class CarSightingRead(CarSightingBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
