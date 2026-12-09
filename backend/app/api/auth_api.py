from fastapi import APIRouter,Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db

from app.schemas.auth_schema import auth_new
from app.schemas.users_schema import UserResponse
from app.services.auth_service import login_service,get_current_user
auth_router = APIRouter(
    prefix = "/auth",
    tags = ['authorization - API']
)

@auth_router.post('/login')
def login(curr : auth_new,db : Session = Depends(get_db)):
    return login_service(curr,db)


@auth_router.get("/me")
def my_profle(user : UserResponse = Depends(get_current_user)):
    return user