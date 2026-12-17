from fastapi import HTTPException,status,Depends
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime,timezone
import jwt

from app.schemas.users_schema import UserResponse
from app.core.security import verify_password,create_access_token,verify_access_token
from app.core.database import get_db
from app.schemas.auth_schema import auth_new
from app.repos.users_repo import finduser_byid,finduser_byemail
from app.core.redis_client import redis_client
from redis import RedisError

def login_service(curr : auth_new,db : Session) :

    user = finduser_byemail(db,curr.email)
    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail = "Invalid email or password ❌")
    
    pswrd_res = verify_password(user.password_hash,curr.password)
    if pswrd_res ==  -1 :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail = "Invalid email or password ❌")
    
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

http_bearer = HTTPBearer()
def get_rev_tok(jti : str) :
    return f"revoked_token:{jti}"

def get_current_user(credentials : HTTPAuthorizationCredentials = Depends(http_bearer), db : Session = Depends(get_db)) :
    token = credentials.credentials
    payload = verify_access_token(token)
    key = get_rev_tok(payload['jti'])

    try :
        res = redis_client.get(key)
        if res :
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Token Not valid !!")
    except RedisError :
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="Sever is offline, try again later")
    
    user = finduser_byid(db,int(payload["sub"]))
    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail = "User Not Found")
    return UserResponse.model_validate(user)

def logout_service(credentials : HTTPAuthorizationCredentials = Depends(http_bearer), db : Session = Depends(get_db)) :
    token = credentials.credentials
    payload = verify_access_token(token)
    jti = payload['jti']
    exp = int(payload['exp']) - int(datetime.now(timezone.utc).timestamp())
    if exp > 0 :
        try :
            key = get_rev_tok(jti)
            exp = int(payload['exp']) - int(datetime.now(timezone.utc).timestamp())
            redis_client.setex(key,exp,'revoked')
        except RedisError :
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                                detail = "Unable to process , try again later ‼️")
        
    return {"message" : "Logout Successfull !!"}