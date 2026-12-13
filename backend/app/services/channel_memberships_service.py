from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.models.channel_memberships_model import Channel_Membership
from app.schemas.channel_memberships_schema import channel_mem_response,channel_mem_create
from app.repos.channels_repo import get_channel_byid
from app.repos.users_repo import finduser_byid
from app.repos.channel_memberships_repo import save,find_all_channel_mems_by_chnlid,find_channel_mem_by_chnlanduserid
from app.repos.memberships_repo import find_mem_byids
from app.services.notifications_service import gen_notification
from app.schemas.users_schema import UserResponse

def create_a_channel_membership(channel_id : int,curr_ch : channel_mem_create,cr_user : UserResponse,db : Session) :
    
    user = finduser_byid(db,curr_ch.user_id)
    if user is None: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="INVALID USER ID !!")
    
    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid channel ID !!")

    memx = find_mem_byids(db,cr_user.id,channel.organization_id)
    if memx is None or memx.role != 'OWNER':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="Only the OWNER can add members to the channel!!")
    
    memx = find_mem_byids(db,user.id,channel.organization_id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="the user is not a member of the channel organization !!")

    channel_mem = find_channel_mem_by_chnlanduserid(db,user.id,channel.id)
    if channel_mem :
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST,
                            detail="given user is already a member of the corresponding Channel !!")
    
    new_ch = Channel_Membership(
        channel_id = channel.id,
        user_id = user.id
    )
    new_ch = save(db,new_ch)
    gen_notification(
        db = db,
        recipient_user_ID = user.id ,
        notification_type = "ADDED_TO_A_CHANNEL",
        title = "NEW_CHANNEL",
        message = f"you were added to this channel-{channel_id}" ,
        entity_type = "CHANNEL" ,
        entity_ID = channel_id
    )
    return channel_mem_response.model_validate(new_ch) 
    
def get_all_channel_memberships(channel_id : int,user : UserResponse, db : Session) :
    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Invalid channel ID !!")
    memx = find_channel_mem_by_chnlanduserid(db,user.id,channel.id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Only the channel members can view the channel-member list !!")

    return find_all_channel_mems_by_chnlid(db,channel_id)