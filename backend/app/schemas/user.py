from pydantic import BaseModel, EmailStr, Field, ConfigDict
import uuid
from datetime import datetime
class UserIn(BaseModel):
    email: EmailStr
    passward: str = Field(min_length=8, max_length=15)
    fullname: str = Field(min_length=1, max_length=100)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    full_name: str
    created_at: datetime