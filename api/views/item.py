from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

class ItemInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)

    @field_validator("name")
    @classmethod
    def nonblank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name must not be blank")
        return value

class ItemView(ItemInput):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
