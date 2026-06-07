from typing import Any

from pydantic import BaseModel, EmailStr, Field, conint, constr


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    details: Any | None = None


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: str | None = "Unknown"
