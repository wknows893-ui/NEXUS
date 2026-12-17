from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.comments_schema import comment_response,comment_create,comment_update
from app.services.comments_service import new_comment,get_all_comments,update_this_comment,delete_this_comment
from app.schemas.users_schema import UserResponse
from app.services.auth_service import get_current_user
comment_router = APIRouter(
    prefix = "",
    tags = ["comment - API"]
)

@comment_router.post("/task/{task_id}/comments",response_model=comment_response)
def create_comment(task_id : int,curr_comment : comment_create,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return new_comment(task_id,curr_comment,user,db) 

@comment_router.get("/task/{task_id}/comments",response_model=list[comment_response])
def find_comments(task_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return get_all_comments(task_id,user,db) 

@comment_router.patch("/comments/{comment_id}",response_model= comment_response)
def update_comment(comment_id : int,payload : comment_update,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return update_this_comment(comment_id,payload,user,db) 

@comment_router.delete("/comments/{comment_id}")
def delete_comment(comment_id : int,user : UserResponse = Depends(get_current_user),db : Session = Depends(get_db)) : 
    return delete_this_comment(comment_id,user,db) 