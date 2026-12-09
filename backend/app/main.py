from fastapi import FastAPI
from app.core.redis_client import redis_client

from app.api.users_api import user_router
from app.api.organizations_api import org_router
from app.api.memberships_api import mem_router
from app.api.projects_api import project_router
from app.api.tasks_api import task_router
from app.api.comments_api import comment_router
from app.api.activity_api import activity_router
from app.api.channels_api import channel_router
from app.api.channel_memberships_api import channel_membership_router
from app.api.messages_api import messages_router
from app.api.notifications_api import notification_router

from app.api.auth_api import auth_router

app = FastAPI()
app.include_router(user_router)
app.include_router(org_router)
app.include_router(mem_router)
app.include_router(project_router)
app.include_router(task_router)
app.include_router(comment_router)
app.include_router(activity_router)
app.include_router(channel_router)
app.include_router(channel_membership_router)
app.include_router(messages_router)
app.include_router(notification_router)
app.include_router(auth_router)

@app.get('/')
def welcome() :
    return {"welcome to the NEXUS backend services."}

@app.get('/health')
def health_check() :
    return {"status" : "ok"}

@app.get("/health/redis")
def redis_health_check() :
    redis_client.ping()
    return {"status" : "ok"}
