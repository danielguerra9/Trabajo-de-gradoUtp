from pydantic import BaseModel, ConfigDict, Field


class SucursalCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    nombre: str = Field(min_length=2, max_length=80)
    ubicacion: str = Field(default="", max_length=150)
