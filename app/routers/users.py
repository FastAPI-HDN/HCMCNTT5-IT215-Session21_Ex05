from typing import List

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import UserResponse
from ..security import decode_access_token


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


security = HTTPBearer()


# =====================================
# Lấy user hiện tại từ JWT
# =====================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    ),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    try:

        payload = decode_access_token(token)

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token không hợp lệ"
            )

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )

    user = (
        db.query(User)
        .filter(User.id == int(user_id))
        .first()
    )

    if user is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Người dùng không tồn tại"
        )

    # =================================
    # Kiểm tra tài khoản còn hoạt động
    # =================================

    if not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa"
        )

    return user


# =====================================
# Kiểm tra Role
# =====================================

def require_roles(
    allowed_roles: List[str]
):

    def role_checker(
        current_user: User = Depends(
            get_current_user
        )
    ):

        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền thực hiện chức năng này"
            )

        return current_user

    return role_checker


# =====================================
# Xem thông tin cá nhân
# Student / Teacher / Manager / Admin
# =====================================

@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_information(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user


# =====================================
# Chức năng nhập điểm
# Teacher / Manager / Admin
# =====================================

@router.post("/grades")
def enter_grade(
    current_user: User = Depends(
        require_roles([
            "teacher",
            "training_manager",
            "admin"
        ])
    )
):

    return {
        "success": True,
        "message": "Bạn được phép nhập điểm",
        "role": current_user.role
    }


# =====================================
# Chức năng xem điểm cá nhân
# =====================================

@router.get("/my-grades")
def get_my_grades(
    current_user: User = Depends(
        require_roles([
            "student",
            "training_manager",
            "admin"
        ])
    )
):

    return {
        "success": True,
        "message": "Bạn được phép xem điểm",
        "user_id": current_user.id
    }


# =====================================
# Quản lý tài khoản
# Manager hạn chế / Admin đầy đủ
# =====================================

@router.get("/manage")
def manage_users(
    current_user: User = Depends(
        require_roles([
            "training_manager",
            "admin"
        ])
    )
):

    return {
        "success": True,
        "message": "Bạn được phép quản lý tài khoản",
        "role": current_user.role
    }