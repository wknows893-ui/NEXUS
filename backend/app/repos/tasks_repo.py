from app.schemas.tasks_schema import task_create
from app.models.tasks_model import Task
from sqlalchemy.orm import Session

def save(db : Session,curr_task : task_create) :
    db.add(curr_task)
    db.commit()
    db.refresh(curr_task)
    return curr_task


def find_tasks_by_prjctid(db : Session,project_id : int) :
    return db.query(Task).filter(Task.project_id == project_id).all()

def find_task_by_id(db : Session,task_id: int) :
    return db.query(Task).filter(Task.id == task_id).first()