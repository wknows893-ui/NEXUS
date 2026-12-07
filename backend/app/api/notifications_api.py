from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.services.notifications_service import get_all_notifications,set_read
from app.schemas.notifications_schema import notification_response

notification_router = APIRouter(
    prefix = "",
    tags = ["Notification - API"]
)

@notification_router.get("/users/{user_id}/notifications",response_model = list[notification_response])
def get_notifications(user_id : int,db : Session =  Depends(get_db)) :
    return get_all_notifications(user_id,db)

@notification_router.patch("/notifications/{notification_id}/read",response_model = notification_response)
def read_notification(notification_id : int,db : Session =  Depends(get_db)) :
    return set_read(notification_id,db)
