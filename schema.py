import pydantic
from errors import HttpError

class CreateAdvertisementRequest(pydantic.BaseModel):
    title: str
    description: str
    owner: str
    price: float
  
    @pydantic.field_validator("title")
    @classmethod
    def validate_title_length(cls, v: str) -> str:
        if len(v) < 1:
            raise ValueError("title must not be empty")
        if len(v) > 50:
            raise ValueError("title must be at most 50 characters long")
        return v

    @pydantic.field_validator("description")
    @classmethod
    def validate_description_length(cls, v: str) -> str:
        if len(v) < 1:
            raise ValueError("description must not be empty")
        return v

    @pydantic.field_validator("owner")
    @classmethod
    def validate_owner_length(cls, v: str) -> str:
        if len(v) < 1:
            raise ValueError("owner must not be empty")
        if len(v) > 75:
            raise ValueError("owner must be at most 75 characters long")
        return v
    
    @pydantic.field_validator("price")
    @classmethod
    def validate_price(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("price must be positive")
        return v


class UpdateAdvertisementRequest(pydantic.BaseModel):
    title: str | None = None
    description: str | None = None
    owner: str | None = None
    price: float | None = None
  
    @pydantic.field_validator("title")
    @classmethod
    def validate_title_length(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v) < 1:
            raise ValueError("title must not be empty")
        if len(v) > 50:
            raise ValueError("title must be at most 50 characters long")
        return v

    @pydantic.field_validator("description")
    @classmethod
    def validate_description_length(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v) < 1:
            raise ValueError("description must not be empty")
        return v

    @pydantic.field_validator("owner")
    @classmethod
    def validate_owner_length(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v) < 1:
            raise ValueError("owner must not be empty")
        if len(v) > 75:
            raise ValueError("owner must be at most 75 characters long")
        return v
    
    @pydantic.field_validator("price")
    @classmethod
    def validate_price(cls, v: float | None) -> float | None:
        if v is None:
            return v
        if v < 0:
            raise ValueError("price must be positive")
        return v


def validate(
        schema: type[CreateAdvertisementRequest | UpdateAdvertisementRequest],
        json_data: dict
):
    try:
        schema_instance = schema(**json_data)
        return schema_instance.model_dump(exclude_unset=True)
    except pydantic.ValidationError as e:
        errors = e.errors()
        for error in errors:
            error.pop("ctx", None)
        raise HttpError(400, errors)