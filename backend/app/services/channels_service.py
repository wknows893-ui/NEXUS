from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.models.channels_model import Channel
from app.schemas.channels_schema import channel_create,channel_response 
from app.repos.organizations_repo import find_org_by_id
from app.repos.users_repo import finduser_byid
from app.repos.memberships_repo import find_mem_byids
from app.repos.channels_repo import save,get_all_channels_by_orgid,get_channel_byid
from app.repos.channel_memberships_repo import find_channel_mem_by_chnlanduserid
from app.schemas.users_schema import UserResponse
from app.models.channel_memberships_model import Channel_Membership

def create_a_channel(org_id : int,curr_ch :channel_create,user : UserResponse, db : Session ) :

    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid organization ID !!")

    mem = find_mem_byids(db,user_id=user.id,org_id=org_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="the creator is not a member of the Organization")    

    new_channel = Channel(
        organization_id = org_id,
        name = curr_ch.name,
        description = curr_ch.description,
        created_by = user.id,
        is_private = curr_ch.is_private
    )

    db.add(new_channel)
    db.flush()

    new_ch_mem = Channel_Membership(
        channel_id = new_channel.id,
        user_id = user.id
    )
    new_ch_mem = save(db,new_ch_mem)

    db.add(new_ch_mem)
    db.commit()
    db.refresh(new_ch_mem)

    return channel_response.model_validate(new_channel)

def get_all_channels(org_id : int,user : UserResponse,db : Session) :

    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid organization ID !!")
    
    mem = find_mem_byids(db,user_id=user.id,org_id=org_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="the creator is not a member of the Organization")   

    return get_all_channels_by_orgid(db,user.id,org_id)

def get_a_channel(channel_id : int,user : UserResponse,db : Session) :

    res = get_channel_byid(db,channel_id) 
    if res is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid Channel ID !!")
    
    mem = find_mem_byids(db,user_id=user.id,org_id=res.organization_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="the creator is not a member of the Organization")   
    if res.is_private :
        memx = find_channel_mem_by_chnlanduserid(db,user.id,channel_id)
        if memx is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="this is a private and channel and only channel members can view it !!"
            )
    return res