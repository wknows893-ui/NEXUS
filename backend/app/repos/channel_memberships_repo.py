from sqlalchemy.orm import Session
from app.models.channel_memberships_model import Channel_Membership

def save(db : Session,curr_ch : Channel_Membership) :
    db.add(curr_ch)
    db.commit()
    db.refresh(curr_ch)
    return curr_ch

def find_all_channel_mems_by_chnlid(db : Session,channel_id : int):
    return db.query(Channel_Membership).filter(Channel_Membership.channel_id ==channel_id).all()

def find_channel_mem_by_chnlanduserid(db : Session,user_id : int,channel_id : int):
    return db.query(Channel_Membership)\
            .filter(Channel_Membership.user_id == user_id and
                    Channel_Membership.channel_id == channel_id)\
            .first()