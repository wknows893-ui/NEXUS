from sqlalchemy.orm  import Session
from app.schemas.memberships_schema import mem_create
from app.models.memberships_model import Membership
from app.models.users_model import User
from app.models.organizations_model import Organization
def save(db : Session,curr_mem : mem_create):
    db.add(curr_mem)
    db.commit()
    db.refresh(curr_mem)
    return curr_mem

def find_user_by_id(db : Session,userid : int) :
    return db.query(User).filter(User.id == userid).first()

def find_org_by_id(db : Session,orgid : int) :
    return db.query(Organization).filter(Organization.id == orgid).first()

def find_users_by_orgid(db : Session,org_id : int) :
    return (
        db.query(User).
        join(Membership,Membership.user_id == User.id).
        filter(Membership.organization_id == org_id)
        .all()
    )
def find_mem_byids(db : Session,user_id : int, org_id : int) :
    return (
        db.query(Membership).
        filter(Membership.user_id == user_id,
               Membership.organization_id == org_id).
        first()
    )