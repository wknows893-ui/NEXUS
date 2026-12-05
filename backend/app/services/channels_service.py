from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.models.channels_model import Channel
from app.schemas.channels_schema import channel_create,channel_response 
from app.repos.organizations_repo import find_org_by_id
from app.repos.users_repo import finduser_byid
from app.repos.memberships_repo import find_mem_byids
from app.repos.channels_repo import save,get_all_channels_by_orgid,get_channel_byid

def create_a_channel(org_id : int,curr_ch :channel_create, db : Session ) :

    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid organization ID !!")

    user = finduser_byid(db,curr_ch.created_by)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid User ID !!")    

    mem = find_mem_byids(db,user_id=curr_ch.created_by,org_id=org_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="the creator is not a member of the Organization")    

    new_channel = Channel(
        organization_id = org_id,
        name = curr_ch.name,
        description = curr_ch.description,
        created_by = curr_ch.created_by,
        is_private = curr_ch.is_private
    )

    new_channel= save(db,new_channel)
    return channel_response.model_validate(new_channel)

def get_all_channels(org_id : int,db : Session) :

    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid organization ID !!")

    return get_all_channels_by_orgid(db,org_id)

def get_a_channel(channel_id : int,db : Session) :

    res = get_channel_byid(db,channel_id) 
    if res is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid Channel ID !!")

    return res