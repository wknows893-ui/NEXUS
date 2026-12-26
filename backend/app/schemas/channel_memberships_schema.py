from pydantic import BaseModel,ConfigDict
from datetime import datetime

class channel_mem_create(BaseModel) :
    user_id : int


class channel_mem_response(BaseModel) :
    model_config = ConfigDict(from_attributes=True)
    id : int
    channel_id : int
    user_id : int
    role : str
    joined_at : datetime