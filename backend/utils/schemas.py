from pydantic import BaseModel, EmailStr

# user class that takes a name, email, and password from the frontend,
# ensuring it meets the correct format.
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str 

# login class that takes an email and password
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# route class that takes in the difficulty and color from the frontend
class RouteCreate(BaseModel):
    difficulty: str
    color: str

# send class that takes in the attempts and v_scale_rating.
class SendCreate(BaseModel):
    attempts: int
    v_scale_rating: int
    route_id: int