from pydantic import BaseModel,ConfigDict
from datetime import datetime
from typing import Optional

class notification_response(BaseModel) :

    model_config = ConfigDict(from_attributes=True)
    id:int
    user_id : int
    type_ : str
    title : str
    message : str
    entity_type : str
    entity_id : int
    is_read : bool
    created_at : datetime

