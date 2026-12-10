from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    first_name: str
    last_name: str
    phone_number: Annotated[str, Field(pattern=r"^\+380[1-9]\d{8}$")]


class UserCreate(UserBase):
    password: str


class UserPublic(UserBase):
    id: UUID
    username: str
    is_admin: bool


class UserInDB(UserPublic):
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"
