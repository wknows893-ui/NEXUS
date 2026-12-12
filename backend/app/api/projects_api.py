from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.schemas.projects_schema import prjct_response,prjct_create
from app.services.projects_service import create_prjct,find_all_projects,find_project_byid
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user

project_router = APIRouter(
    prefix="",
    tags = ["projects - api"]
)

@project_router.post("/organizations/{org_id}/projects",response_model=prjct_response)
def create_project(org_id : int,curr_project : prjct_create,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) :
    return create_prjct(org_id,curr_project,user,db)

@project_router.get("/organizations/{org_id}/projects",response_model=list[prjct_response])
def list_all_projects(org_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) :
    return find_all_projects(org_id,user,db)

@project_router.get("/projects/{project_id}",response_model=prjct_response)
def get_project_byid(project_id : int,user : UserResponse = Depends(get_current_user), db : Session = Depends(get_db)) :
    return find_project_byid(project_id,user,db)