import redis

r = redis.Redis.from_url("redis://localhost:6379", decode_responses=True)
print(r.keys("message_store:TechNova:*"))
