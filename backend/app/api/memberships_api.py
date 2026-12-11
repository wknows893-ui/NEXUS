from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.schemas.memberships_schema import mem_create,mem_response
from app.schemas.users_schema import UserResponse
from app.services.memberships_service import create_mem,find_mem
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user

mem_router = APIRouter(
    prefix="/organizations",
    tags = ["memberships - api"]
)

@mem_router.post("/{org_id}/members",response_model=mem_response)
def new_membership(current_mem : mem_create,org_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)):
    return create_mem(current_mem,org_id,user,db)

@mem_router.get("/{org_id}/members",response_model=list[UserResponse])
def list_all_members(org_id : int,user : UserResponse = Depends(get_current_user), db : Session = Depends(get_db)):
    return find_mem(org_id,user,db)