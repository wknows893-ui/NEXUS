from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db


from app.schemas.messages_schema import message_create,message_response,message_update
from app.services.messages_service import new_message,get_all_messages,update_this_message,delete_this_message
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user
from app.core.rate_limit import message_rate_limit

messages_router = APIRouter(
    prefix = "",
    tags = ["messages - API"]
)

@messages_router.post("/channels/{channel_id}/messages",response_model=message_response)
def create_message(channel_id : int,curr_message : message_create,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db),ntg : None = Depends(message_rate_limit)) : 
    return new_message(channel_id,curr_message,user,db) 

@messages_router.get("/channels/{channel_id}/messages",response_model=list[message_response])
def find_message(channel_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return get_all_messages(channel_id,user,db) 

@messages_router.patch("/messages/{message_id}",response_model= message_response)
def update_message(message_id : int,payload : message_update,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return update_this_message(message_id,payload,user,db) 

@messages_router.delete("/messages/{message_id}")
def delete_message(message_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return delete_this_message(message_id,user,db) 