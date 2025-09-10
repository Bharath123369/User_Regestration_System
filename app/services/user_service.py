from app.database.mongodb import users, tokens
from app.utils.password_utils import hash_password, verify_password, is_strong_password
from app.exceptions.custom_exceptions import (
    DuplicateUserException,
    PasswordPolicyException,
    TooManyResetRequests,
    TokenExpiredException,
)
# from app.utils.jwt_handler import verify_access_token
from datetime import datetime, timedelta, date
import uuid
from fastapi import HTTPException,Header
import logging
from app.utils.decorators import get_current_user


MAX_RESET = 3
TOKEN_TTL_HOURS = 24

def register_user(data):
    # Check for duplicate user
    if users.find_one({"username": data.username}):
        raise DuplicateUserException()

    # Password strength check
    if not is_strong_password(data.password):
        raise PasswordPolicyException()

    # Hash password
    data.password = hash_password(data.password)

    # Convert to dict
    doc = data.dict()

    # Fix: Convert any date fields to datetime
    for field in ["dob", "doj"]:
        if field in doc and isinstance(doc[field], date) and not isinstance(doc[field], datetime):
            doc[field] = datetime.combine(doc[field], datetime.min.time())

    doc["password_changed_at"] = datetime.utcnow()

    # Insert into MongoDB
    users.insert_one(doc)
    return {"message": "Successfully Registered", "status": True}

def change_password(user, old, new):
    users.find_one({"_id": user})
    if not verify_password(old, user["password"]):
        raise PasswordPolicyException()
    if not is_strong_password(new):
        raise PasswordPolicyException()
    if verify_password(new, user["password"]):
        raise PasswordPolicyException()

    new_h = hash_password(new)
    users.update_one(
        {"_id": user["_id"]},
        {"$set": {"password": new_h, "password_changed_at": datetime.utcnow()}}
    )
    return {"message": "Password changed", "status": True}

def generate_reset_token(username):
    u = users.find_one({"username": username})
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    record = tokens.find_one({"username": username})
    if record and record.get("count", 0) >= MAX_RESET and record["created_at"] > datetime.utcnow() - timedelta(hours=TOKEN_TTL_HOURS):
        raise TooManyResetRequests()

    token = str(uuid.uuid4())
    tokens.update_one(
        {"username": username},
        {"$set": {
            "token": token,
            "created_at": datetime.utcnow(),
            "count": (record.get("count", 0) + 1) if record else 1
        }},
        upsert=True
    )
    return token

def confirm_reset_token(username, token, new_password):
    record = tokens.find_one({"username": username})
    if not record or record["token"] != token or record["created_at"] < datetime.utcnow() - timedelta(hours=TOKEN_TTL_HOURS):
        raise TokenExpiredException()

    if not is_strong_password(new_password):
        raise PasswordPolicyException()

    new_h = hash_password(new_password)
    users.update_one(
        {"username": username},
        {"$set": {"password": new_h, "password_changed_at": datetime.utcnow()}}
    )
    tokens.delete_one({"username": username})
    return {"message": "Password reset", "status": True}
