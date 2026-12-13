from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.schemas.messages_schema import message_update,message_response,message_create
from app.repos.channels_repo import get_channel_byid
from app.repos.users_repo import finduser_byid
from app.repos.memberships_repo import find_mem_byids
from app.models.messages_model import Message
from app.repos.messages_repo import save,find_messages_by_channelid,find_messages_byid,delete_message
from app.repos.channel_memberships_repo import find_channel_mem_by_chnlanduserid
from app.schemas.users_schema import UserResponse

def new_message(channel_id : int,curr_msg : message_create,cur_user : UserResponse,db : Session) :

    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid channel id !!")

    memx = find_channel_mem_by_chnlanduserid(db,cur_user.id,channel.id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="you are not a member of the channel organization")
    
    new_message = Message(
        channel_id = channel_id,
        sender_id = cur_user.id,
        content = curr_msg.content
    )
    new_message = save(db,new_message)
    return message_response.model_validate(new_message)

def get_all_messages(channel_id : int,cur_user : UserResponse,db : Session) :

    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid channel id !!")

    memx = find_channel_mem_by_chnlanduserid(db,cur_user.id,channel.id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Only channel members are allowed to view all messages !!")
    
    return find_messages_by_channelid(db,channel_id)

def update_this_message(message_id : int,payload : message_update,cur_user : UserResponse,db : Session) :

    message = find_messages_byid(db,message_id)
    if message is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Message id !!")
    if message.sender_id != cur_user.id :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Only the sender can update/delete their messages")
    updates = payload.model_dump(exclude_unset=True)
    for field,value in updates.items() :
         setattr(message,field,value)
    message = save(db,message)
    return message

def delete_this_message(message_id : int,cur_user : UserResponse,db : Session) :

    message = find_messages_byid(db,message_id)
    if message is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Message id !!")
    
    if message.sender_id != cur_user.id :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Only the sender can update/delete their messages")
    delete_message(db,message)
    return {"this message was successfull DELETED !!"}
