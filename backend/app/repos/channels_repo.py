from sqlalchemy.orm import Session
from app.models.channels_model import Channel

from app.schemas.channels_schema import channel_create

def save(db : Session,curr_ch : channel_create) :
    db.add(curr_ch)
    db.commit()
    db.refresh(curr_ch)
    return curr_ch

def get_all_channels_by_orgid(db : Session,org_id : int) :

    return db.query(Channel).filter(Channel.organization_id == org_id).all()

def get_channel_byid(db : Session,channel_id : int) :
    return db.query(Channel).filter(Channel.id == channel_id).first()