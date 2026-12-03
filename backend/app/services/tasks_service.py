from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.schemas.tasks_schema import task_create,task_response,task_update
from app.models.tasks_model import Task
from app.repos.projects_repo import find_projects_by_prjctid
from app.repos.users_repo import finduser_byid
from app.repos.tasks_repo import save,find_tasks_by_prjctid,find_task_by_id
from app.repos.memberships_repo import find_mem_byids

def create_new_task(prjct_id : int,curr_task : task_create,db : Session) :

    project = find_projects_by_prjctid(db,prjct_id)
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project id !!")

    user = finduser_byid(db,curr_task.creator_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Creator id !!")

    mem = find_mem_byids(db,user.id,project.organization_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Creator is not a member of the Project Organization !!")

    if curr_task.assignee_id :
            
            mem = find_mem_byids(db,curr_task.assignee_id,project.organization_id)
            if mem is None :
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail = "Asignee is not a member of the Project Organization !!")


    new_task = Task(
        project_id = prjct_id,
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
    if payload.assignee_id :
                
                mem = find_mem_byids(db,payload.assignee_id,res.organization_id)
                if mem is None :
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                        detail = "Asignee is not a member of the Task Organization !!")
                
    updates = payload.model_dump(exclude_unset=True)

    if updates.get("status") == "COMPLETED" and "completed_at" not in updates :
        updates["completed_at"] = datetime.now(timezone.utc)

    if updates.get("status") != "completed" and "completed_at" not in updates :
        updates["status"] = None

    for field,value in updates.items() :
        setattr(res,field,value)

    res = save(db,res)
    return task_response.model_validate(res)
