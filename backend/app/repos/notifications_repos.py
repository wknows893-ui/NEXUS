from sqlalchemy.orm import Session
from app.models.notifications_model import Notification

def find_notifications_by_userid(db : Session,user_id : int):
    return db.query(Notification).filter(Notification.user_id == user_id).all()

def save(db:Session,curr : Notification) :
    db.add(curr)
    db.commit()
    db.refresh(curr)
    return curr

def find_notifications_by_id(db : Session,notification_id : int) :
    return db.query(Notification).filter(Notification.id == notification_id).first()