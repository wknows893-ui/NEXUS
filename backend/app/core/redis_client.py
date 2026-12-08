import os
from dotenv import load_dotenv
from redis import Redis

load_dotenv()

redis_client = Redis.from_url(
    os.environ["REDIS_URL"],
    decode_responses = True,
)
