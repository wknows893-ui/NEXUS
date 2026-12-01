from app.schemas.organizations_schema import org_create,org_response
from app.models.organizations_model import Organization
from app.models.memberships_model import Membership
from app.repos.organizations_repo import find_org_by_name,find_org_by_id,find_org_by_slug,save,flush
from app.repos.users_repo import finduser_byid
from sqlalchemy.orm import Session
from fastapi import HTTPException,status


def find_org(curr_org : int,db : Session) :
    res = find_org_by_id(db,curr_org)

    if res is None :
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                             detail = "Organization doesn't exist !!")
         
    return org_response.model_validate(res)

def create_org(curr_org : org_create,db : Session) :
    res = find_org_by_name(db,curr_org.name)
    if res :
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail = "Organization with such name already exists !! ")
    res = find_org_by_slug(db,curr_org.slug)
    if res :
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="org with such slug already exists !!") 
    res = finduser_byid(db,curr_org.owner_id)
    if res is None :
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                              detail = "invalid user id !! ")
    new_org = Organization(
         name = curr_org.name,
         slug = curr_org.slug,
         description = curr_org.description,
         owner_id = curr_org.owner_id,
    )
    db.add(new_org)
    flush(db)

    new_mem = Membership(
          user_id = curr_org.owner_id,
          organization_id = new_org.id,
          role = "OWNER",
    )
    db.add(new_mem)
    db.commit()
    
    return org_response.model_validate(new_org)