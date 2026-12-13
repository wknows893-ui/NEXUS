from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.schemas.channel_memberships_schema import channel_mem_create,channel_mem_response
from app.services.channel_memberships_service import create_a_channel_membership,get_all_channel_memberships
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user

channel_membership_router = APIRouter(
    prefix = "",
    tags = ["channel membership - API"]
)

@channel_membership_router.post("/channels/{channel_id}/members",response_model=channel_mem_response)
def create_channel_membership(channel_id :  int,curr_mem : channel_mem_create,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) :
    return create_a_channel_membership(channel_id,curr_mem,user,db)

@channel_membership_router.get("/channels/{channel_id}/members",response_model=list[channel_mem_response])
def get_channel_memberships(channel_id :  int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) :
    return get_all_channel_memberships(channel_id,user,db)

