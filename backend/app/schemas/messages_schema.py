from pydantic import BaseModel,ConfigDict
from datetime import datetime
from typing import Optional

class message_create(BaseModel) :

    sender_id : int
    content : str


class message_response(BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    id : int
    channel_id : int
    sender_id : int
    content : str
    created_at : datetime
    updated_at : datetime
    deleted_at : datetime | None


class message_update(BaseModel) :

    content : Optional[str] = None