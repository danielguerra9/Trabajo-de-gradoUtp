from pydantic import BaseModel, ConfigDict, Field


class PreguntaCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    descripcion: str = Field(min_length=3, max_length=300)
