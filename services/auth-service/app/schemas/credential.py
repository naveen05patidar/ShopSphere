from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    model_validator,
    field_validator,
)

from datetime import datetime


class CredentialCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(min_length=1)

    email: EmailStr | None = None

    phone: str | None = None

    password_hash: str = Field(min_length=1)

    roles: list[str] = ["customer"]

    is_active: bool = True


@field_validator("email")
@classmethod
def normalise_email(cls, value: EmailStr | None) -> EmailStr | None:
    if value is None:
        return None

    return value.strip().lower()


@model_validator(mode="after")
def validate_min_one_field(self):
    if not self.email and not self.phone:
        raise ValueError("Email or phone is required")

    return self


class CredentialResponse(BaseModel) : 
    model_config = ConfigDict(extra="forbid")

    user_id	:str
    email :	EmailStr| None
    phone :	str| None
    roles :	list[str]
    is_active :	bool
    created_at :datetime
    updated_at :datetime