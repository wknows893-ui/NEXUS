from fastapi import HTTPException,status
from sqlalchemy.orm import Session

from app.schemas.tasks_schema import task_create,task_response,task_update
from app.models.tasks_model import Task
from app.repos.projects_repo import find_projects_by_prjctid
from app.repos.users_repo import finduser_byid
from app.repos.tasks_repo import save,find_tasks_by_prjctid,find_task_by_id

def create_new_task(prjct_id : int,curr_task : task_create,db : Session) :

    res = find_projects_by_prjctid(db,prjct_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project id !!")

    res = finduser_byid(db,prjct_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Creator id !!")

    new_task = Task(
        project_id = curr_task.project_id,
        title = curr_task.title,
        description = curr_task.description,
        status = curr_task.status,
        priority = curr_task.priority,
        assignee_id = curr_task.assignee_id,
        creator_id = curr_task.creator_id,
        due_date = curr_task.due_date
    )
    new_task = save(db,new_task)
    return task_response.model_validate(new_task)

def find_all_tasks_prjctid(prjct_id : int,db : Session) :

    res = find_projects_by_prjctid(db,prjct_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project ID !!")

    return find_tasks_by_prjctid(db,prjct_id)

def find_all_tasks_taskid(task_id : int,db : Session) :

    res = find_task_by_id(db,task_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task ID !!")

    return res

def update_task_byid(task_id : int,payload : task_update,db : Session) :

    res = find_task_by_id(db,task_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task ID !!")
    updates = payload.model_dump(exclude_unset=True)

    for field,value in updates.items() :
        setattr(res,field,value)
    res = save(db,res)
    return task_response.model_validate(res)
