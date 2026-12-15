from app.core.redis_client import redis_client
from redis import RedisError
from fastapi import Request,HTTPException,status

def login_rate_limit(request : Request) -> None:

    ip = request.client.host
    key = f"rate_limit:login:{ip}"
    try :

        count = redis_client.incr(key)
        if count == 1:
            redis_client.expire(key,60)
        if count > 5 :
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many login requests, try after {redis_client.ttl(count)} seconds"
            )
        
    except RedisError:
        pass

def message_rate_limit(request : Request) -> None:

    ip = request.client.host
    key = f"rate_limit:message:{ip}"
    try :

        count = redis_client.incr(key)
        if count == 1:
            redis_client.expire(key,60)
        if count > 20 :
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many login requests, try after {redis_client.ttl(count)} seconds"
            )
        
    except RedisError:
        pass   