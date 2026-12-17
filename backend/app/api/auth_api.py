from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.schemas.auth_schema import auth_new
from app.schemas.users_schema import UserResponse
from app.services.auth_service import login_service,get_current_user,logout_service
from app.core.rate_limit import login_rate_limit
auth_router = APIRouter(
    prefix = "/auth",
    tags = ['authorization - API']
)

@auth_router.post('/login')
def login(curr : auth_new,db : Session = Depends(get_db),ntg : None = Depends(login_rate_limit)):
    return login_service(curr,db)


@auth_router.get("/me")
def my_profle(user : UserResponse = Depends(get_current_user)):
    return user

@auth_router.post("/logout")
def logout(msg : dict = Depends(logout_service)) :
    return msg