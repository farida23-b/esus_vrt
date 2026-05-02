from typing import Optional

from pydantic import BaseModel
from app.models.user import UserRole


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str
    role: Optional[UserRole] = None
