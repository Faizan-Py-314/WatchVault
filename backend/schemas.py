from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from models import RatingOption

class User(BaseModel):
    email: EmailStr
    username: str = Field(min_length=1, max_length=100)
    full_name: str = Field(min_length=1, max_length=200)

class UserCreate(User):
    password: str = Field(min_length=1)

class UserResponse(User):
    model_config = ConfigDict(from_attributes=True)
    id: int

class Token(BaseModel):
    access_token: str
    token_type: str

class Content(BaseModel):
    title: str
    description: str
    rating: RatingOption

class ContentCreate(Content):
    pass

class ContentResponse(Content):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    image_path: str
    time: datetime

class ContentUpdate(BaseModel):
    title: str | None = Field(default=None)
    description: str | None = Field(default=None)
    rating: RatingOption | None = Field(default=None)
