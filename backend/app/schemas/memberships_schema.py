from pydantic import BaseModel,ConfigDict
from datetime import datetime 

class mem_create(BaseModel) :

    user_id : int
    role : str

class mem_response(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    user_id : int
    organization_id : int
    role : str
    joined_at : datetime