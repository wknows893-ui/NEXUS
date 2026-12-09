from pydantic import BaseModel,EmailStr

class auth_new(BaseModel) :

    email : EmailStr
    password : str
