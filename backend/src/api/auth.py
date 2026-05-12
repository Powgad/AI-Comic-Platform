from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
from src.core.database import get_db
from src.core.security import security_manager
from src.core.config import settings
from src.core.dependencies import get_current_active_user
from src.models.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
from src.services.user_service import user_service

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """用户注册"""
    try:
        # 创建用户
        user = await user_service.create_user(user_data, db)

        # 生成JWT token
        access_token = security_manager.create_access_token(
            data={"sub": str(user.id)}
        )

        return TokenResponse(
            access_token=access_token,
            user=UserResponse.model_validate(user)
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login", response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """用户登录"""
    user = await user_service.authenticate_user(
        user_data.email,
        user_data.password,
        db
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误"
        )

    # 生成JWT token
    access_token = security_manager.create_access_token(
        data={"sub": str(user.id)}
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user = Depends(get_current_active_user)
):
    """获取当前用户信息"""
    return UserResponse.model_validate(current_user)