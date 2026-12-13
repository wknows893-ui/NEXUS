from sqlalchemy.orm import Session
from sqlalchemy import or_,and_
from app.models.channels_model import Channel
from app.models.channel_memberships_model import Channel_Membership
from app.repos.channel_memberships_repo import find_channel_mem_by_chnlanduserid

from app.schemas.channels_schema import channel_create

def save(db : Session,curr_ch : channel_create) :
    db.add(curr_ch)
    db.commit()
    db.refresh(curr_ch)
    return curr_ch

def chnl_help(chnl : Channel,db : Session,user_id : int,org_id : int) :
    if chnl.organization_id == org_id :
        if chnl.is_private == False:
            return True
        else :
            mem = find_channel_mem_by_chnlanduserid(db,user_id,chnl.id)
            if mem : return True
    return False

def get_all_channels_by_orgid(db : Session,user_int : int,org_id : int) :
    channels = db.query(Channel).filter(Channel.organization_id == org_id).all()
    return [
        chnl for chnl in channels if chnl_help(chnl,db,user_int,org_id)
    ]

def get_channel_byid(db : Session,channel_id : int) :
    return db.query(Channel).filter(Channel.id == channel_id).first()