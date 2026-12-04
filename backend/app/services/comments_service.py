from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.schemas.comments_schema import comment_update,comment_response,comment_create
from app.models.tasks_model import Task
from app.models.comments_model import Comment
from app.repos.users_repo import finduser_byid
from app.repos.tasks_repo import find_task_by_id
from app.repos.comments_repo import save,find_comments_by_id,find_comments_by_taskid,delete_comment
from app.repos.memberships_repo import find_mem_byids
from app.repos.projects_repo import find_projects_by_prjctid
from app.services.activity_service import record_activity

def new_comment(task_id : int,curr_comment : comment_create,db : Session) :

    task = find_task_by_id(db,task_id)
    if task is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task id !!")

    user = finduser_byid(db,curr_comment.author_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Author id !!")

    prjct = find_projects_by_prjctid(db,task.project_id)
    mem = find_mem_byids(db,user.id,prjct.organization_id)

    if mem is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "the author id doesnt belong to the corresponding organization !!")
    
    new_comment = Comment(
        task_id = task_id,
        author_id = curr_comment.author_id,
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
    return comment_response.model_validate(new_comment)

def get_all_comments(task_id : int,db : Session) :

    task = find_task_by_id(db,task_id)
    if task is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task id !!")
    
    return find_comments_by_taskid(db,task_id)

def update_this_comment(comment_id : int,payload : comment_update,db : Session) :

    comment = find_comments_by_id(db,comment_id)
    if comment is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid comment id !!")

    updates = payload.model_dump(exclude_unset=True)
    for field,value in updates.items() :
         setattr(comment,field,value)
    comment = save(db,comment)
    return comment

def delete_this_comment(comment_id : int,db : Session) :

    comment = find_comments_by_id(db,comment_id)
    if comment is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid comment id !!")

    delete_comment(db,comment)
    return {"this comment was successfull DELETED !!"}
