from pydantic import BaseModel,EmailStr,ConfigDict
from datetime import datetime
from typing import Optional

class org_create(BaseModel) :

    name : str
    slug : str
    description : str
    owner_id : int


class org_response(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    name : str
    slug : str
    owner_id : int
    description : str | None
    created_at : datetime
    updated_at : datetime

class org_update(BaseModel) :

    name : Optional[str]  =  None
    slug : Optional[str]  =  None
    description : Optional[str]  =  None