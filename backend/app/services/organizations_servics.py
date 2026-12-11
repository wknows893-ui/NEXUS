from app.schemas.organizations_schema import org_create,org_response,org_update
from app.models.organizations_model import Organization
from app.models.memberships_model import Membership
from app.repos.organizations_repo import find_org_by_name,find_org_by_id,find_org_by_slug,save,flush
from app.repos.users_repo import finduser_byid
from app.repos.memberships_repo import find_mem_byids
from app.schemas.users_schema import UserResponse
from sqlalchemy.orm import Session
from fastapi import HTTPException,status

from app.core.redis_client import redis_client
from redis import RedisError

org_cache_ttl_insecs = 300
def org_cache_key(org_id:int) -> str:
      return f"organization:{org_id}"

def find_org(curr_org : int,db : Session) :
    cached_org_key = org_cache_key(curr_org)
    try :
          cached_org = redis_client.get(cached_org_key)
          if cached_org :
                return org_response.model_validate_json(cached_org)
    except RedisError :
          pass
    
    res = find_org_by_id(db,curr_org)

    if res is None :
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                             detail = "Organization doesn't exist !!")
    
    response = org_response.model_validate(res)
    try :
          redis_client.set(cached_org_key,response.model_dump_json(),ex = org_cache_ttl_insecs)
    except RedisError :
          pass
    
    return response

def create_org(curr_org : org_create,user : UserResponse,db : Session) :
    res = find_org_by_name(db,curr_org.name)
    if res :
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail = "Organization with such name already exists !! ")
    res = find_org_by_slug(db,curr_org.slug)
    if res :
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="org with such slug already exists !!") 
    new_org = Organization(
         name = curr_org.name,
         slug = curr_org.slug,
         description = curr_org.description,
         owner_id = user.id,
    )
    db.add(new_org)
    flush(db)

    new_mem = Membership(
          user_id = user.id,
          organization_id = new_org.id,
          role = "OWNER",
    )
    db.add(new_mem)
    db.commit()
    
    return org_response.model_validate(new_org)

def update_this_organization(org_id : int,payload : org_update,user : UserResponse, db : Session) :
      orgn = find_org_by_id(db,org_id)
      if orgn is None :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Invalid Organization ID !!")
      
      memx = find_mem_byids(db,user.id,orgn.id)
      if memx is None and memx.role != "OWNER" :
            raise HTTPException(

                  status_code=status.HTTP_403_FORBIDDEN,
                  detail="Only the Owner of the organization can update this organization details !!"
            )
      
      if payload.slug is not None:
            slug_sim = find_org_by_slug(db,payload.slug)
            if slug_sim is not None :
                  raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail = "org with such slugb already exists !!")

      updates = payload.model_dump(exclude_unset=True)

      for field,val in updates.items() :
            setattr(orgn,field,val)
      orgn = save(db,orgn)
      cached_org_key = org_cache_key(org_id)
      try :
            cached_org = redis_client.get(cached_org_key)
            if cached_org :
                  redis_client.delete(cached_org_key)
      except RedisError :
            pass

      return org_response.model_validate(orgn)
