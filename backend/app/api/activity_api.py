from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.services.activity_service import get_all_activities
from app.schemas.activity_schema import activity_response
activity_router = APIRouter(
    prefix = "",
    tags = ["activity - API"]
)

@activity_router.get("/organizations/{org_id}/activities",response_model = list[activity_response])
def get_activites(org_id : int,db : Session =  Depends(get_db)) :
    return get_all_activities(org_id,db)
