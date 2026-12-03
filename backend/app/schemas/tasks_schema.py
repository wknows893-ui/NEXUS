from pydantic import BaseModel,ConfigDict
from typing import Optional
from datetime import datetime 

class task_create(BaseModel) :

    project_id : int
    title : str
    description : str
    status : str
    priority : str
    assignee_id : Optional[int] =  None
    creator_id : int
    due_date : datetime

class task_response(BaseModel) :

    model_config = ConfigDict(from_attributes=True)
    id : int
    project_id : int
    title : str
    description : str
    status : str
    priority : str
    assignee_id : Optional[int] =  None
    creator_id : int
    due_date : datetime
    created_at : datetime
    updated_at : datetime
    completed_at : Optional[datetime] =  None

class task_update(BaseModel) :

    title : Optional[str] = None
    description : Optional[str] = None
    status : Optional[str] = None
    priority : Optional[str] = None
    assignee_id : Optional[int] =  None
    due_date : Optional[datetime] =  None
    completed_at : Optional[datetime] =  None