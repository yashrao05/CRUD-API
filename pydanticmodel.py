from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


# request schema
class UserCreate(BaseModel):
    name: str = Field( ..., min_length=2, max_length=50, description="User name must be between 2 and 50 characters" )
    email: EmailStr
    


# response schema 
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    

    class Config:
        from_attributes = True

