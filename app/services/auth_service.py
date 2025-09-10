from app.database.mongodb import users
from app.utils.password_utils import verify_password
from app.utils.jwt_handler import create_access_token
from fastapi import HTTPException
from datetime import datetime

def login_user(username: str, password: str):
    # Fetch user from MongoDB
    u = users.find_one({"username": username})
    if not u:
        return {"error": "Invalid username or password"}

    # Verify password
    if not verify_password(password, u["password"]):
        return {"error": "Invalid username or password"}

    # FIX: Pass a dictionary to create_access_token
    token = create_access_token({"user_id": str(u["_id"])})
    print(token)

    return {"message": f"Successfully login with Username : {username}","access_token": token, "token_type": "bearer"}



