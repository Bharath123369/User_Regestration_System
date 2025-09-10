from fastapi import HTTPException

class BaseAppException(HTTPException):
    status_code: int = 400
    message: str = "An error occurred"

    def __init__(self):
        super().__init__(status_code=self.status_code, detail=self.message)


class DuplicateUserException(BaseAppException):
    status_code = 400
    message = "User already exists"


class PasswordPolicyException(BaseAppException):
    status_code = 422
    message = "Weak password or reuse"


class TooManyResetRequests(BaseAppException):
    status_code = 429
    message = "Too many reset requests"


class TokenExpiredException(BaseAppException):
    status_code = 400
    message = "Reset token expired or invalid"
