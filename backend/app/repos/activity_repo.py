from sqlalchemy.orm import Session
from app.models.activity_model import Activity

def find_activities_by_orgid(org_id : int,db :  Session) :
    return db.query(Activity).filter(Activity.organization_id == org_id).all()