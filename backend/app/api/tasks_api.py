from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.tasks_schema import task_create,task_response,task_update
from app.services.tasks_service import create_new_task,find_all_tasks_prjctid,find_all_tasks_taskid,update_task_byid

task_router = APIRouter(
    prefix="",
    tags= ["tasks - API"]
)

@task_router.post("/projects/{project_id}/tasks",response_model=task_response)
def create_task(project_id : int,curr_task : task_create,db : Session = Depends(get_db)) :
    return create_new_task(project_id,curr_task,db)

@task_router.get("/projects/{projects_id}/tasks",response_model=list[task_response])
def find_task(project_id : int,db : Session = Depends(get_db)) :
    return find_all_tasks_prjctid(project_id,db)

@task_router.get("/tasks/{task_id}",response_model=task_response)
def get_tasks_by_id(task_id : int,db : Session = Depends(get_db)) :
    return find_all_tasks_taskid(task_id,db)

@task_router.patch("/tasks/{task_id}",response_model=task_response)
def update_task_by_id(task_id : int,curr_task : task_update,db : Session =  Depends(get_db)) :
    return update_task_byid(task_id,curr_task,db)