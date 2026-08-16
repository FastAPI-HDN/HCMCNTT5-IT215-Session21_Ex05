from fastapi import FastAPI

from .database import Base, engine
from .routers.auths import router as auth_router
from .routers.users import router as user_router


# Tạo bảng database
Base.metadata.create_all(
    bind=engine
)


app = FastAPI(
    title="LMS Secure Authentication API",
    version="1.0.0"
)


# Authentication
app.include_router(
    auth_router
)


# Users / Authorization
app.include_router(
    user_router
)


@app.get("/")
def root():

    return {
        "message": "LMS Secure API is running"
    }