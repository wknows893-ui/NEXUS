from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas.organizations_schema import org_create,org_response,org_update
from app.services.organizations_servics import find_org,create_org,update_this_organization
from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.schemas.users_schema import UserResponse

org_router = APIRouter(
    prefix="/organizations",
    tags = ["organizations - api"]
)

@org_router.post('/',response_model=org_response)
def new_organization(curr_org : org_create,user : UserResponse = Depends(get_current_user),db : Session =  Depends(get_db)) :
    return create_org(curr_org,user,db)

@org_router.get('/{org_id}',response_model= org_response)
def find_organization(org_id : int,db : Session = Depends(get_db)) :
    return find_org(org_id,db)

@org_router.patch('/{org_id}',response_model=org_response)
def update_organization(org_id : int,curr_org : org_update,user : UserResponse = Depends(get_current_user),db :Session = Depends(get_db)) :
    return update_this_organization(org_id,curr_org,user,db)