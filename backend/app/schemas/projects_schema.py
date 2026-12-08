from pydantic import BaseModel,ConfigDict,TypeAdapter
from datetime import datetime

class prjct_create(BaseModel) :

    name : str
    description : str
    status : str
    owner_id : int
    deadline : datetime



class prjct_response(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    organization_id : int
    name : str
    description : str
    status : str
    owner_id : int
    created_at : datetime
    updated_at : datetime
    deadline : datetime

prjct_adapter = TypeAdapter(list[prjct_response])