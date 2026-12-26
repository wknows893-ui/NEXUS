from sqlalchemy.orm import Session
from fastapi import HTTPException,status

from app.schemas.memberships_schema import mem_create,mem_response
from app.repos.memberships_repo import save,find_org_by_id,find_user_by_id,find_mem_by_orgid,find_mem_byids
from app.models.memberships_model import Membership
from app.schemas.users_schema import UserResponse

def create_mem(current_mem : mem_create,org_id : int,usernig : UserResponse,db : Session) :
    user = find_user_by_id(db,current_mem.user_id)
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid User ID !!")

    org = find_org_by_id(db,org_id)
    if org is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "Invalid Organization ID !!")

    creator_mem = find_mem_byids(db,usernig.id,org_id)

    if creator_mem is None :
         raise HTTPException(
             status_code=status.HTTP_401_UNAUTHORIZED,
             detail="creator is not a member of the corresponding organization !!"
         )
    if creator_mem.role != 'OWNER' :
         raise HTTPException(
             status_code=status.HTTP_403_FORBIDDEN,
             detail="Only OWNER can add new members!!"
         )
    
    mem = find_mem_byids(db,user.id,org.id)
    if mem :
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                             detail= "Given user is already a member of this Organization !!")
    
    new_mem  = Membership(
        user_id = current_mem.user_id,
        organization_id = org_id,
        role  = current_mem.role
    )

    save(db,new_mem)
    return mem_response.model_validate(new_mem)

def find_mem(org_id : int,user :  UserResponse, db : Session) :
    
    res = find_org_by_id(db,org_id)
    if res is None :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail = "Invalid Organization ID !!")
    
    memx = find_mem_byids(db,user.id,org_id)
    if memx is None :
          raise HTTPException(
               status_code=status.HTTP_401_UNAUTHORIZED,
               detail="Only Organiztion Members can view the member list !!"
          )
    return find_mem_by_orgid(db,org_id)