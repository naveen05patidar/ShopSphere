from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr | None = None

    phone: str | None = None

    password: str = Field(
        min_length=8,
        max_length=128,
    )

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


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr | None = None

    phone: str | None = None

    password: str = Field(
        min_length=1,
        max_length=128,
    )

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
