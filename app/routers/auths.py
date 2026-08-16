import os
from datetime import datetime, timedelta

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status
)

from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, LoginHistory
from ..schemas import (
    LoginRequest,
    LoginResponse
)
from ..security import (
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


MAX_LOGIN_ATTEMPTS = int(
    os.getenv(
        "MAX_LOGIN_ATTEMPTS",
        "5"
    )
)

LOCK_TIME_MINUTES = int(
    os.getenv(
        "LOCK_TIME_MINUTES",
        "15"
    )
)


@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):

    user = (
        db.query(User)
        .filter(User.email == data.email)
        .first()
    )

    ip_address = request.client.host

    user_agent = request.headers.get(
        "user-agent"
    )

    # =====================================
    # Không tìm thấy user
    # =====================================

    if user is None:

        history = LoginHistory(
            user_id=None,
            email=data.email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=False
        )

        db.add(history)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác"
        )

    # =====================================
    # Kiểm tra tài khoản bị khóa vĩnh viễn
    # =====================================

    if not user.is_active:

        history = LoginHistory(
            user_id=user.id,
            email=user.email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=False
        )

        db.add(history)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa"
        )

    # =====================================
    # Kiểm tra khóa tạm thời
    # =====================================

    if user.locked_until is not None:

        if datetime.utcnow() < user.locked_until:

            remaining = (
                user.locked_until - datetime.utcnow()
            ).seconds // 60 + 1

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Tài khoản đang bị khóa. "
                    f"Vui lòng thử lại sau {remaining} phút."
                )
            )

        else:

            user.locked_until = None
            user.failed_login_attempts = 0

            db.commit()

    # =====================================
    # Kiểm tra password bằng Bcrypt
    # =====================================

    password_correct = verify_password(
        data.password,
        user.password
    )

    if not password_correct:

        user.failed_login_attempts += 1

        # Lưu lịch sử đăng nhập thất bại
        history = LoginHistory(
            user_id=user.id,
            email=user.email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=False
        )

        db.add(history)

        # =================================
        # Đủ 5 lần → khóa 15 phút
        # =================================

        if (
            user.failed_login_attempts
            >= MAX_LOGIN_ATTEMPTS
        ):

            user.locked_until = (
                datetime.utcnow()
                + timedelta(
                    minutes=LOCK_TIME_MINUTES
                )
            )

            db.commit()

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Bạn đã nhập sai quá số lần cho phép. "
                    "Tài khoản bị khóa 15 phút."
                )
            )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác"
        )

    # =====================================
    # Đăng nhập thành công
    # =====================================

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login = datetime.utcnow()

    history = LoginHistory(
        user_id=user.id,
        email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
        success=True
    )

    db.add(history)

    db.commit()

    # =====================================
    # Sinh JWT
    # =====================================

    token = create_access_token(
        user_id=user.id,
        role=user.role
    )

    return {
        "success": True,
        "access_token": token,
        "token_type": "bearer"
    }