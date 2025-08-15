from pydantic import BaseModel,EmailStr,conint
from typing import Optional
from datetime import datetime


# class Post(BaseModel):
#     title: str
#     content:str
#     published:bool=True

# class CreatePost(Post):
#     title: str
#     content:str
#     published:bool=True

# class UpdatePost(Post):
#     published:bool


class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserRespose(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    class Config:
        orm_mode = True  # This allows Pydantic to work with SQLAlchemy models
        # This is necessary to convert SQLAlchemy models to Pydantic models

class UserLogin(BaseModel):
    email: EmailStr
    password: str



class PostBase(BaseModel):
    title: str
    content:str
    published:bool=True


class PostCrete(PostBase):
    pass

class Post(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner:UserRespose

    class Config:
        orm_mode = True  # This allows Pydantic to work with SQLAlchemy models
        # This is necessary to convert SQLAlchemy models to Pydantic models


class PostOut(BaseModel):
    Post: Post
    votes: int
    
    class Config:
        orm_mode = True  # This allows Pydantic to work with SQLAlchemy models
        # This is necessary to convert SQLAlchemy models to Pydantic models

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None


class VoteCreate(BaseModel):
    post_id: int
    dir: conint(le=1)  # type: ignore # dir can only be 0 or 1
