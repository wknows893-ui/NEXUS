from fastapi import HTTPException,status,Depends
from sqlalchemy.orm import Session
from datetime import datetime,timezone
import re

from app.schemas.comments_schema import comment_update,comment_response,comment_create
from app.schemas.users_schema import UserResponse
from app.models.tasks_model import Task
from app.models.comments_model import Comment
from app.repos.users_repo import finduser_byid
from app.repos.tasks_repo import find_task_by_id
from app.repos.comments_repo import save,find_comments_by_id,find_comments_by_taskid,delete_comment
from app.repos.memberships_repo import find_mem_byids
from app.repos.projects_repo import find_projects_by_prjctid
from app.services.activity_service import record_activity
from app.services.notifications_service import gen_notification
from app.models.users_model import User
from app.services.auth_service import get_current_user

def new_comment(task_id : int,curr_comment : comment_create,user : UserResponse,db : Session) :

    task = find_task_by_id(db,task_id)
    if task is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task id !!")
    
    prjct = find_projects_by_prjctid(db,task.project_id)
    mem = find_mem_byids(db,user.id,prjct.organization_id)

    if mem is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "the author id doesnt belong to the corresponding organization !!")
    
    new_comment = Comment(
        task_id = task_id,
        author_id = user.id,
        content = curr_comment.content
    )

    db.add(new_comment)
    db.flush()

    record_activity(
        db = db,
        organization_id=prjct.organization_id,
        actor_id=user.id,
        entity_type="COMMENT",
        entity_id=new_comment.id,
        action="COMMENT_CREATED",
        metadata_={
            "content" : new_comment.content
        }
    )
    db.commit()
    db.refresh(new_comment)
    a1 = find_mentions(db,new_comment.content)
    user = finduser_byid(db,user.id)
    send_mentions(db,new_comment,user,a1)
    db.commit()
    return comment_response.model_validate(new_comment)

def get_all_comments(task_id : int,user : UserResponse,db : Session) :

    task = find_task_by_id(db,task_id)
    if task is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task id !!")

    project = find_projects_by_prjctid(db,task.project_id)
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "project not found !!")
    
    mem = find_mem_byids(db,user.id,project.organization_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Only the organization members can view the comments !!")
    
    return find_comments_by_taskid(db,task_id)

def update_this_comment(comment_id : int,payload : comment_update,user : UserResponse,db : Session) :

    comment = find_comments_by_id(db,comment_id)
    if comment is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid comment id !!")

    updates = payload.model_dump(exclude_unset=True)

    if user.id != comment.author_id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail = "Only the author of this comment can edit it !!")
    if payload.content :
        a1 = find_mentions(db,comment.content)
        a2 = find_mentions(db,payload.content)
        a3 = a2 - a1
        user = finduser_byid(db,comment.author_id)
        if user is None :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail = "Invalid Author id !!")
        send_mentions(db,comment,user,a3)

    for field,value in updates.items() :
         setattr(comment,field,value)
    comment = save(db,comment)
    return comment

def delete_this_comment(comment_id : int,user : UserResponse,db : Session) :

    comment = find_comments_by_id(db,comment_id)
    if comment is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid comment id !!")
    if user.id != comment.author_id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail = "Only the author of this comment can delete it !!")
    
    delete_comment(db,comment)
    return {"this comment was successfull DELETED !!"}


def send_mentions(db : Session,curr_com : Comment,user : User,user_ids : set) :
    task = find_task_by_id(db,curr_com.task_id)
    project = find_projects_by_prjctid(db,task.project_id)

    for id in user_ids :
        if id == user.id :
            continue

        mem = find_mem_byids(db,id,project.organization_id)
        if mem :
            gen_notification(
                db = db,
                recipient_user_ID = id ,
                notification_type = "COMMENT_MENTION",
                title = "you were mentioned in a comment.",
                message = f"{user.name} mentioned you in a task comment" ,
                entity_type = "COMMENT" ,
                entity_ID = curr_com.id
            )

def find_mentions(db: Session,cont : str) :
    user_ids = {int(uid)
                for uid in re.findall(r"@user:(\d+)",cont)
                if finduser_byid(db,int(uid))}
    
    return user_ids
