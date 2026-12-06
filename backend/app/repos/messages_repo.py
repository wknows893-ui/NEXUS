from sqlalchemy.orm import Session
from app.models.messages_model import Message
from datetime import datetime,UTC
def save(db : Session,curr : Message) :
    db.add(curr)
    db.commit()
    db.refresh(curr)
    return curr

def find_messages_byid(db : Session,message_id: int) :
    return db.query(Message).filter(Message.id == message_id,
                                    Message.deleted_at.is_(None)).first()

def find_messages_by_channelid(db : Session,channel_id : int) :
    return db.query(Message).filter(Message.channel_id == channel_id,
                                     Message.deleted_at.is_(None)).all()

def delete_message(db : Session,curr: Message):
    curr.deleted_at = datetime.now(UTC)
    db.commit()