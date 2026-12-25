from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

CONFIG = ConfigDict(extra="forbid", populate_by_name=True)


class EvaluacionCreate(BaseModel):
    model_config = CONFIG

    plantilla_id: int


class RespuestaUpdate(BaseModel):
    model_config = CONFIG

    respuesta: Literal["si", "no"]
    observacion: str = Field(default="", max_length=300)
