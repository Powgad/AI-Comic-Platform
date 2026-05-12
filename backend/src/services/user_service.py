from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import Optional, Dict
from src.models.user import User
from src.models.schemas import UserCreate

class UserService:
    """用户服务"""

    async def create_user(
        self,
        user_data: UserCreate,
        db: AsyncSession
    ) -> User:
        """创建新用户"""
        try:
            user = User(
                email=user_data.email,
                username=user_data.username,
                full_name=user_data.full_name
            )
            user.set_password(user_data.password)

            db.add(user)
            await db.commit()
            await db.refresh(user)

            return user

        except IntegrityError:
            await db.rollback()
            raise Exception("邮箱或用户名已存在")

    async def authenticate_user(
        self,
        email: str,
        password: str,
        db: AsyncSession
    ) -> Optional[User]:
        """验证用户"""
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user:
            return None

        if not user.verify_password(password):
            return None

        return user

    async def get_user_by_id(
        self,
        user_id: int,
        db: AsyncSession
    ) -> Optional[User]:
        """根据ID获取用户"""
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_user_by_email(
        self,
        email: str,
        db: AsyncSession
    ) -> Optional[User]:
        """根据邮箱获取用户"""
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def update_user(
        self,
        user_id: int,
        update_data: Dict,
        db: AsyncSession
    ) -> Optional[User]:
        """更新用户信息"""
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return None

        # 更新字段
        for field, value in update_data.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)

        await db.commit()
        await db.refresh(user)

        return user

# 全局实例
user_service = UserService()