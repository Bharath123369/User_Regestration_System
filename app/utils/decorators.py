from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from functools import wraps
from time import time
from app.utils.jwt_handler import verify_access_token
from app.database.mongodb import users
import logging
from datetime import datetime
import inspect
from bson import ObjectId

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/user/login")

def log_execution_time(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start = time()
        # Handle sync and async functions
        if inspect.iscoroutinefunction(func):
            result = await func(*args, **kwargs)
        else:
            result = func(*args, **kwargs)
        duration = (time() - start) * 1000
        logging.info(f"{func.__name__} executed in {duration:.2f} ms")
        return result
    return wrapper

  
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = verify_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    user = users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Optional: Password expiration logic
    if user.get("password_changed_at"):
        if isinstance(user["password_changed_at"], datetime):
            if (datetime.utcnow() - user["password_changed_at"]).days >= 30:
                raise HTTPException(status_code=403, detail="Password expired")

    return user