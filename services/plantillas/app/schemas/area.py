from pydantic import BaseModel, ConfigDict, Field


class AreaCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    nombre: str = Field(min_length=2, max_length=80)
