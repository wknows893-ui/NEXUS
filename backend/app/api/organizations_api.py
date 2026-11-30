from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas.organizations_schema import org_create,org_response
from app.schemas.memberships_schema import mem_create,mem_response
from app.schemas.users_schema import UserResponse
from app.services.organizations_servics import find_org,create_org
from app.services.memberships_service import create_mem,find_mem

from app.core.database import get_db

org_router = APIRouter(
    prefix="/organizations",
    tags = ["organizations - api"]
)

@org_router.post('/',response_model=org_response)
def new_organization(curr_org : org_create,db : Session =  Depends(get_db)) :
    return create_org(curr_org,db)

@org_router.get('/{org_id}',response_model= org_response)
def find_organization(org_id : int,db : Session = Depends(get_db)) :
    return find_org(org_id,db)

@org_router.post("/{org_id}/members",response_model=mem_response)
def new_membership(current_mem : mem_create,org_id : int,db : Session = Depends(get_db)):
    return create_mem(current_mem,org_id,db)

@org_router.get("/{org_id}/members",response_model=list[UserResponse])
def list_all_members(org_id : int, db : Session = Depends(get_db)):
    return find_mem(org_id,db)