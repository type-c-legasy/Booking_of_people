from pydantic import BaseModel, EmailStr

class SUserRegister(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    profession: str