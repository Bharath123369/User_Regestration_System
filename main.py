from fastapi import FastAPI, BackgroundTasks
from app.routes.user_router import router as user_router
import logging

app = FastAPI(title="User Registration Module")
logging.basicConfig(filename="user.log", level=logging.INFO,
                    format='[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] [%(funcName)s()] [%(threadName)s] [%(message)s]' )

app.include_router(user_router, prefix="/user", tags=["User"])
