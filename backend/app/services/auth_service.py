from fastapi import HTTPException,status,Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime,timezone
import jwt

from app.schemas.users_schema import UserResponse
from app.core.security import verify_password,create_access_token,SECRET_KEY,ALGORITHM,verify_access_token
from app.core.database import get_db
from app.schemas.auth_schema import auth_new
from app.repos.users_repo import finduser_byid,finduser_byemail


def login_service(curr : auth_new,db : Session) :

    user = finduser_byemail(db,curr.email)
    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail = "Invalid email id !!")
    pswrd_res = verify_password(user.password_hash,curr.password)
    if pswrd_res ==  -1 :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail = "Invlid Password")
    now = datetime.now(timezone.utc)
    payload = {
        "sub" : str(user.id),
        "iat" : now,
        "nbf" : now,
    }
    return {
        "access_token" :  create_access_token(payload),
        "token_type" : "bearer"
    }

oauth2_bearer = OAuth2PasswordBearer(tokenUrl='/auth/login')
def get_current_user(token : str = Depends(oauth2_bearer), db : Session = Depends(get_db)) :

    payload = verify_access_token(token)
    user = finduser_byid(db,int(payload["sub"]))
    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail = "User Not Found")
    return UserResponse.model_validate(user)