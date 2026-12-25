from pydantic import BaseModel, ConfigDict, Field, SecretStr


class LoginRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )

    username: str = Field(min_length=3, max_length=50, description="The username of the user.")
    password: SecretStr = Field(min_length=8, max_length=1024, description="The password of the user.")
