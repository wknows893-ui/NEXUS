from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone

from app.schemas.tasks_schema import task_create,task_response,task_update
from app.models.tasks_model import Task
from app.repos.projects_repo import find_projects_by_prjctid
from app.repos.users_repo import finduser_byid
from app.repos.tasks_repo import save,find_tasks_by_prjctid,find_task_by_id
from app.repos.memberships_repo import find_mem_byids
from app.services.activity_service import record_activity
from app.services.notifications_service import gen_notification
from app.schemas.users_schema import UserResponse

def create_new_task(prjct_id : int,curr_task : task_create,usernig : UserResponse,db : Session) :

    project = find_projects_by_prjctid(db,prjct_id)
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project id !!")

    mem = find_mem_byids(db,usernig.id,project.organization_id)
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
        creator_id = usernig.id,
        due_date = curr_task.due_date
    )

    db.add(new_task)
    db.flush()

    record_activity(
        db = db,
        organization_id=project.organization_id,
        actor_id=new_task.creator_id,
        entity_type="TASK",
        entity_id=new_task.id,
        action="TASK_CREATED",
        metadata_={
            "title" : curr_task.title,
            "priority" : curr_task.priority 
        }
    )

    db.commit()
    db.refresh(new_task)
    if curr_task.assignee_id :
            gen_notification(
                    db = db,
                    recipient_user_ID = curr_task.assignee_id ,
                    notification_type = "TASK_ASSIGNED",
                    title = "you were assigned a task",
                    message = f"{usernig.name} assigned you a task" ,
                    entity_type = "TASK" ,
                    entity_ID = new_task.id
            )

    return task_response.model_validate(new_task)

def find_all_tasks_prjctid(prjct_id : int,user : UserResponse,db : Session) :

    res = find_projects_by_prjctid(db,prjct_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project ID !!")
    mem = find_mem_byids(db,user.id,res.organization_id)
    if mem is None :
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                             detail = "Only the organziation members can view the projects !!")
    return find_tasks_by_prjctid(db,prjct_id)

def find_all_tasks_taskid(task_id : int,user : UserResponse,db : Session) :

    tasks = find_task_by_id(db,task_id)
    if tasks is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task ID !!")
    
    project = find_projects_by_prjctid(db,tasks.project_id)
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project ID !!")
    
    mem = find_mem_byids(db,user.id,project.organization_id)
    if mem is None :
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                             detail = "Only the organziation members can view the tasks !!")
    
    return tasks

def update_task_byid(task_id : int,payload : task_update,user : UserResponse,db : Session) :

    res = find_task_by_id(db,task_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid task ID !!")
    project = find_projects_by_prjctid(db,res.project_id)
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Project ID !!")
    act_mem = find_mem_byids(db,user.id,project.organization_id)
    if act_mem is None :
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                             detail = "ONLY THE MEMBERS OF THE ORGANIZATION CAN UPDATE THE TASK INFO...")
    if payload.assignee_id :
                
                mem = find_mem_byids(db,payload.assignee_id,project.organization_id)
                if mem is None :
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                        detail = "Asignee is not a member of the Task Organization !!")
                
    updates = payload.model_dump(exclude_unset=True)

    if updates.get("status") == "COMPLETED" and "completed_at" not in updates :
        updates["completed_at"] = datetime.now(timezone.utc)

    elif updates.get("status") :
        updates["completed_at"] = None

    for field,value in updates.items() :
        setattr(res,field,value)

    db.add(res)
    db.flush()

    if payload.assignee_id and payload.status :
            record_activity(
                db = db,
                organization_id=project.organization_id,
                actor_id=user.id,
                entity_type="TASK",
                entity_id=task_id,
                action="TASK_ASSIGNED & TASK_STATUS_CHANGED",
                metadata_={
                    "Assignee_id" : payload.assignee_id,
                    "status" : payload.status
                }
            )

    elif payload.assignee_id :
            record_activity(
                db = db,
                organization_id=project.organization_id,
                actor_id=user.id,
                entity_type="TASK",
                entity_id=task_id,
                action="TASK_ASSIGNED",
                metadata_={
                    "Assignee_id" : payload.assignee_id
                }
            )
    elif payload.status :
            record_activity(
                db = db,
                organization_id=project.organization_id,
                actor_id=user.id,
                entity_type="TASK",
                entity_id=task_id,
                action="TASK_STATUS_CHANGED",
                metadata_={
                    "status" : payload.status
                }
            )

    db.commit()
    db.refresh(res)
    user =  finduser_byid(db,user.id)
    if payload.assignee_id :
            gen_notification(
                    db = db,
                    recipient_user_ID = payload.assignee_id ,
                    notification_type = "TASK_ASSIGNED",
                    title = "you were assigned a task",
                    message = f"{user.name} assigned you a task" ,
                    entity_type = "TASK" ,
                    entity_ID = res.id
            )

    return task_response.model_validate(res)
