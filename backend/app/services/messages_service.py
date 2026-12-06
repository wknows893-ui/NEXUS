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

def new_message(channel_id : int,curr_msg : message_create,db : Session) :

    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid channel id !!")

    user = finduser_byid(db,curr_msg.sender_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid sender id !!")

    memx = find_channel_mem_by_chnlanduserid(db,user.id,channel.id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="sender is not a member of the channel organization")
    
    new_message = Message(
        channel_id = channel_id,
        sender_id = curr_msg.sender_id,
        content = curr_msg.content
    )
    new_message = save(db,new_message)
    return message_response.model_validate(new_message)

def get_all_messages(channel_id : int,db : Session) :

    channel = get_channel_byid(db,channel_id)
    if channel is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid channel id !!")
    
    return find_messages_by_channelid(db,channel_id)

def update_this_message(message_id : int,payload : message_update,db : Session) :

    message = find_messages_byid(db,message_id)
    if message is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Message id !!")

    updates = payload.model_dump(exclude_unset=True)
    for field,value in updates.items() :
         setattr(message,field,value)
    message = save(db,message)
    return message

def delete_this_message(message_id : int,db : Session) :

    message = find_messages_byid(db,message_id)
    if message is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Message id !!")
    delete_message(db,message)
    return {"this message was successfull DELETED !!"}
