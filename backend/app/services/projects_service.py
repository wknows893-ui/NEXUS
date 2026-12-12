from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from pydantic import TypeAdapter

from app.models.projects_model import Project
from app.schemas.projects_schema import prjct_create,prjct_response,prjct_adapter
from app.repos.users_repo import finduser_byid
from app.repos.organizations_repo import find_org_by_id
from app.repos.projects_repo import save,find_projects_by_orgid,find_projects_by_prjctid
from app.repos.memberships_repo import find_mem_byids
from app.services.activity_service import record_activity
from app.core.redis_client import redis_client
from redis.exceptions import RedisError
from app.schemas.users_schema import UserResponse

PROJECT_CACHE_TTL_SECONDS = 300


def project_cache_key(project_id: int) -> str:
    return f"project:{project_id}"
def org_project_cache_key(org_id: int) -> str:
    return f"organization:{org_id}:projects"

def create_prjct(org_id : int,curr_prjct : prjct_create,user : UserResponse,db : Session) :
    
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
        owner_id = user.id,
        deadline = curr_prjct.deadline
    )

    db.add(new_project)
    db.flush()
    record_activity(
        db = db,
        organization_id=org_id,
        actor_id=user.id,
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
    
    prjct_cache_key = project_cache_key(new_project.id)
    org_cache_key = org_project_cache_key(org.id)
    resp = prjct_response.model_validate(new_project)
    try :
        redis_client.set(prjct_cache_key,resp.model_dump_json(),PROJECT_CACHE_TTL_SECONDS)
        redis_client.delete(org_cache_key)
    except RedisError:
        pass
    
    return resp

def find_all_projects(org_id : int,user : UserResponse,db : Session) :
    org_prjct_key = org_project_cache_key(org_id)

    res = find_org_by_id(db,org_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail= "Invalid Organization ID !!")
    mem = find_mem_byids(db,user.id,org_id)
    if mem is None :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail = "only the members of the organization can view the project list !!")
    
    try :
        prjct_list = redis_client.get(org_prjct_key)
        if prjct_list is not None :
            return prjct_adapter.validate_json(prjct_list)
    except RedisError :
        pass

    prjct_list = find_projects_by_orgid(db,org_id)
    projects : list[prjct_response] = prjct_adapter.validate_python(
        prjct_list,from_attributes=True
    )
    try :
        redis_client.set(org_prjct_key,prjct_adapter.dump_json(projects),ex = PROJECT_CACHE_TTL_SECONDS)
    except RedisError :
        pass
    return projects


def find_project_byid(prjct_id : int, user : UserResponse,db : Session) :
    cache_key = project_cache_key(prjct_id)

    res = find_projects_by_prjctid(db,prjct_id) 
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid project ID !!")
    memx = find_mem_byids(db,user.id,res.organization_id)
    if memx is None :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Only the members of the organization can view the corresponding Organization projects !!")
    
    try:
        cached_project = redis_client.get(cache_key)
        if cached_project is not None:
            return prjct_response.model_validate_json(cached_project)
    except RedisError:
        pass

    response = prjct_response.model_validate(res)

    try:
        redis_client.set(cache_key, response.model_dump_json(), ex=PROJECT_CACHE_TTL_SECONDS)
    except RedisError:
        pass

    return response
