from argon2 import PasswordHasher
from argon2.exceptions import VerificationError,VerifyMismatchError
import jwt
from uuid import uuid4
import os
from dotenv import load_dotenv
from datetime import datetime,timedelta,timezone
from fastapi import HTTPException,status
from jwt import ExpiredSignatureError,InvalidTokenError

hasher = PasswordHasher()
load_dotenv()

def hash_password(password : str) -> str :
    return hasher.hash(password)

def verify_password(hashed_password : str,raw_password : str) -> int :
    try : 
        hasher.verify(hashed_password,raw_password)
        print("Password Matched !! ✅")
        return 1
    except VerifyMismatchError:
        print('Invalid password !! ❌')
        return -1
    except VerificationError :
        print('Corrupted password !! 🚨')
        return -1

acces_tok_exp = 30
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def create_access_token(data : dict) :

    to_encode = data.copy()
    exp = datetime.now(timezone.utc) + timedelta(minutes = acces_tok_exp)

    to_encode.update({
        'exp' : exp,
        'jti' : str(uuid4())
    })
    token = jwt.encode(
        to_encode,
        SECRET_KEY,
        ALGORITHM
    )
    return token 

def verify_access_token(token : str) :
    cred_exc = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    try : 
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options= {"require" : ["sub","exp","jti"]}
        )
        if payload is not None :
            return payload
    except ExpiredSignatureError: 
        cred_exc.detail = "Token Expired ⌛️"
        raise cred_exc
    except InvalidTokenError :
        cred_exc.detail = "Invalid Token ie.( malformed or wrong claim or missing claim )🚨"
        raise cred_exc