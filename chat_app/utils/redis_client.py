import redis
from django.conf import settings

def get_redis_connection():
    """Get Redis connection pool"""
    redis_url = getattr(settings, 'REDIS_URL', 'redis://127.0.0.1:6379/1')
    return redis.from_url(redis_url, decode_responses=True)

def store_registration_data(email, username, password_hash, otp, ttl=86400):
    """Store registration data in Redis (TTL: 24 hours by default)"""
    r = get_redis_connection()
    
    reg_key = f"register:{email}"
    data = {
        'username': username,
        'password_hash': password_hash,
        'email': email,
        'otp': otp
    }
    
    r.delete(reg_key)
    for key, value in data.items():
        r.hset(reg_key, key, value)
    r.expire(reg_key, ttl)
    
    return True

def get_registration_data(email):
    """Retrieve registration data from Redis"""
    r = get_redis_connection()
    reg_key = f"register:{email}"
    data = r.hgetall(reg_key)
    return data if data else None

def verify_otp(email, otp):
    """Verify OTP for given email"""
    r = get_redis_connection()
    reg_key = f"register:{email}"
    stored_otp = r.hget(reg_key, 'otp')
    
    if stored_otp and stored_otp == otp:
        return True
    return False

def delete_registration_data(email):
    """Delete registration data from Redis after successful verification"""
    r = get_redis_connection()
    reg_key = f"register:{email}"
    r.delete(reg_key)
    return True

def get_ttl(email):
    """Get remaining TTL for registration key"""
    r = get_redis_connection()
    reg_key = f"register:{email}"
    ttl = r.ttl(reg_key)
    return ttl if ttl > 0 else None
