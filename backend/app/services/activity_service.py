from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from datetime import datetime,timezone
from app.models.activity_model import Activity

from app.schemas.activity_schema import activity_response
from app.repos.activity_repo import find_activities_by_orgid

def get_all_activities(org_id,db : Session) :
    res = find_activities_by_orgid(org_id,db)
    return res


def record_activity(
    db : Session,
    organization_id : int,
    actor_id : int,
    entity_type :str,
    entity_id : int,
    action :  str,
    metadata_ : dict | None
) :
    new_act = Activity(
        organization_id = organization_id,
        actor_id = actor_id,
        entity_type = entity_type,
        entity_id = entity_id,
        action = action,
        metadata_ = metadata_ 
    )

    db.add(new_act)