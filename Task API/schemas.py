from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------- User Schemas ----------------

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    hashed_password: str
    password: str = Field(..., min_length=6, max_length=20)
    
class UserLogin(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    # email: EmailStr
    # hashed_password: str
    password: str = Field(..., min_length=6, max_length=20)
    


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr


# ---------------- Task Schemas ----------------

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=60)
    description: str | None = None
    deadline: date 


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=60)
    description: str | None = None
    deadline: date | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str | None = None
    description: str | None = None
    deadline: date | None = None
    msg: str | None