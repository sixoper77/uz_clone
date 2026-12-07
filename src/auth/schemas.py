from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field


class User(BaseModel):
    first_name: str
    last_name: str
    phone_number: Annotated[str, Field(pattern=r"^\+380[1-9]\d{8}$")]
    is_admin: bool


class UserInDb(User):
    id: UUID
    hashed_password: str
