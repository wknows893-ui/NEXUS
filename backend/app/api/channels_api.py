from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.services.channels_service import create_a_channel,get_all_channels,get_a_channel
from app.schemas.channels_schema import channel_create,channel_response
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user

channel_router = APIRouter(
    prefix = "",
    tags = ["channel - API"]
)

@channel_router.post("/organizations/{org_id}/channels",response_model = channel_response)
def create_chanel(org_id : int,curr_ch : channel_create,user : UserResponse = Depends(get_current_user),db : Session =  Depends(get_db)) :
    return create_a_channel(org_id,curr_ch,user,db)

@channel_router.get("/organizations/{org_id}/channels",response_model = list[channel_response])
def get_channels(org_id : int,user : UserResponse = Depends(get_current_user),db : Session =  Depends(get_db)) :
    return get_all_channels(org_id,user,db)

@channel_router.get("/channel/{channel_id}",response_model = channel_response)
def get_channel(channel_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) :
    return get_a_channel(channel_id,user,db)