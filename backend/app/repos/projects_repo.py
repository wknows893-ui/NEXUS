from sqlalchemy.orm import Session
from app.schemas.projects_schema import prjct_create
from app.models.projects_model import Project

def save(db : Session,curr_prjct : prjct_create) :
    db.add(curr_prjct)
    db.commit()
    db.refresh(curr_prjct)
    return curr_prjct

def find_projects_by_orgid(db : Session,org_id : int) :
    return db.query(Project).filter(Project.organization_id == org_id).all()

def find_projects_by_prjctid(db : Session,prjct_id : int) :
    return db.query(Project).filter(Project.id == prjct_id).first()