from typing import List, Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

CONFIG = ConfigDict(extra="forbid", populate_by_name=True)


class PlantillaCreate(BaseModel):
    model_config = CONFIG

    nombre: str = Field(min_length=3, max_length=120)
    descripcion: str = Field(default="", max_length=300)


class PlantillaUpdate(PlantillaCreate):
    estado: Literal["activa", "inactiva"]


class AsignacionUpdate(BaseModel):
    model_config = CONFIG

    usuarios: List[UUID]
