from pydantic import BaseModel,ConfigDict
from datetime import datetime
from typing import Optional

class activity_response(BaseModel) :

    model_config = ConfigDict(from_attributes=True)

    id : int
    organization_id : int
    actor_id : int
    entity_type :str
    entity_id : int
    action : str
    metadata_ : dict
    created_at : datetime