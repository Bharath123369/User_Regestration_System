from app.config.settings import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_MINUTES
from datetime import datetime, timedelta
from jose import jwt, JWTError

def create_access_token(data: dict):
    """Generate a JWT token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    to_encode.update({"exp": expire})
    # Ensure sub is a string
    if "_id" in to_encode:
        to_encode["sub"] = str(to_encode["_id"])
        del to_encode["_id"]
        
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_access_token(token: str):
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None
    


