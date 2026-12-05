from pydantic import BaseModel,ConfigDict
from datetime import datetime


class channel_create(BaseModel) :

    name : str
    description : str
    created_by : int
    is_private : bool


class channel_response(BaseModel) :

    model_config = ConfigDict(from_attributes=True)

    id : int
    organization_id : int
    name : str
    description : str
    created_by : int
    is_private : bool
    created_at : datetime