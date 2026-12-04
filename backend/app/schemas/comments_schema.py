from pydantic import BaseModel,ConfigDict
from datetime import datetime
from typing import Optional

class comment_create(BaseModel) :

    author_id : int
    content : str


class comment_response(BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    id : int
    task_id : int
    author_id : int
    content : str
    created_at : datetime
    updated_at : datetime


class comment_update(BaseModel) :

    task_id : Optional[int] = None
    author_id : Optional[int] = None
    content : Optional[str] = None