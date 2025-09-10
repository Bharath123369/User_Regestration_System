from fastapi import APIRouter, Depends, BackgroundTasks
from app.models.request_model import (RegisterUser, LoginModel, ChangePasswordModel,
                                  ForgotPasswordRequest)
from app.models.response_model import ResponseModel, TokenModel
from app.services import user_service, auth_service
from app.utils.decorators import log_execution_time, get_current_user

router = APIRouter()

# Register
@router.post("/register", response_model=ResponseModel)
@log_execution_time
async def register(user: RegisterUser):
    return user_service.register_user(user)

# Login
@router.post("/login", response_model=TokenModel)
@log_execution_time
async def login(creds: LoginModel):
    return auth_service.login_user(creds.username, creds.password)

# Change password (logged-in user)
@router.post("/change-password", response_model=ResponseModel)
def change_password(payload: ChangePasswordModel,current=Depends(get_current_user)):
    return user_service.change_password(current, payload.old_password, payload.new_password)


# Forgot password request
@router.post("/forgot-password", response_model=ResponseModel)
def forgot_password(req: ForgotPasswordRequest, bg: BackgroundTasks):
    token = user_service.generate_reset_token(req.username)
    # stub background task
    bg.add_task(lambda: print(f"Email sent with token {token}"))
    return {"message": f"Reset token sent if user exists", "status": True}

# Confirm reset with token
@router.post("/reset-password", response_model=ResponseModel)
def reset_password(username: str, token: str, new_password: str):
    return user_service.confirm_reset_token(username, token, new_password)
