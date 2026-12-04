from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.projects_model import Project
from app.schemas.projects_schema import prjct_create,prjct_response
from app.repos.users_repo import finduser_byid
from app.repos.organizations_repo import find_org_by_id
from app.repos.projects_repo import save,find_projects_by_orgid,find_projects_by_prjctid
from app.repos.memberships_repo import find_mem_byids
from app.services.activity_service import record_activity

def create_prjct(org_id : int,curr_prjct : prjct_create,db : Session) :

    user = finduser_byid(db,curr_prjct.owner_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail= "Invalid User ID !!")
    
    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail= "Invalid Organization ID !!")
    mem = find_mem_byids(db,user.id,org.id)
    if mem is None : 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                        detail= "owner of this project is not a member of the corresponding organization !!")
    new_project = Project(
        organization_id = org_id,
        name = curr_prjct.name,
        description = curr_prjct.description,
        status = curr_prjct.status,
        owner_id = curr_prjct.owner_id,
        deadline = curr_prjct.deadline
    )

    db.add(new_project)
    db.flush()

    record_activity(
        db = db,
        organization_id=org_id,
        actor_id=curr_prjct.owner_id,
        entity_type="PROJECT",
        entity_id=new_project.id,
        action="PROJECT_CREATED",
        metadata_={
            "status" : curr_prjct.status,
            "deadline" : curr_prjct.deadline.isoformat() 
        }
    )

    db.commit()
    db.refresh(new_project)

    return prjct_response.model_validate(new_project)

def find_all_projects(org_id : int,db : Session) :
    res = find_org_by_id(db,org_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail= "Invalid Organization ID !!")

    return find_projects_by_orgid(org_id,db)


def find_project_byid(prjct_id : int, db : Session) :
    res = find_projects_by_prjctid(db,prjct_id) 
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project ID !!")

    return prjct_response.model_validate(res)