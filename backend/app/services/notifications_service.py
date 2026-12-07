from sqlalchemy.orm import Session
from fastapi import HTTPException,status
from app.models.notifications_model import Notification
from app.repos.users_repo import finduser_byid
from app.repos.notifications_repos import find_notifications_by_id,save,find_notifications_by_userid
from app.schemas.notifications_schema import notification_response

def get_all_notifications(user_id : int,db : Session) :
    user = finduser_byid(db,user_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "invalid user id !!")

    return find_notifications_by_userid(db,user_id)

def set_read(notification_id : int,db : Session) :
    notification = find_notifications_by_id(db,notification_id)
    if notification is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "invalid notification id !!")

    setattr(notification,"is_read",True)
    save(db,notification)
    return notification_response.model_validate(notification)

def gen_notification(
        db: Session,
        recipient_user_ID : int ,
        notification_type : str ,
        title : str ,
        message : str ,
        entity_type : str ,
        entity_ID : int 
) :
    new_not = Notification(
        user_id = recipient_user_ID,
        type_ = notification_type,
        title = title,
        message = message,
        entity_type = entity_type,
        entity_id = entity_ID,
    )
    save(db,new_not)