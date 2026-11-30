from sqlalchemy.orm import Session
from fastapi import HTTPException,status

from app.schemas.memberships_schema import mem_create,mem_response
from app.repos.memberships_repo import save,find_org_by_id,find_user_by_id,find_users_by_orgid
from app.models.memberships_model import Membership

def create_mem(current_mem : mem_create,org_id : int,db : Session) :

    res = find_user_by_id(db,current_mem.user_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid User ID !!")

    res = find_org_by_id(db,org_id)
    if res is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Organization ID !!")
    
    new_mem  = Membership(
        user_id = current_mem.user_id,
        organization_id = org_id,
        role  = current_mem.role
    )

    save(db,new_mem)
    return mem_response.model_validate(new_mem)

def find_mem(org_id : int, db : Session) :
    res = find_org_by_id(db,org_id)
    if res is None :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail = "Invalid Organization ID !!")
    return find_users_by_orgid(db,org_id)