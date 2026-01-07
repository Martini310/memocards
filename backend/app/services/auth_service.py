from typing import Tuple
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import User, UserRole, PlanType
from ..repositories.user_repository import UserRepository
from ..repositories.refresh_token_repository import RefreshTokenRepository
from ..schemas.auth import UserRegister, UserLogin
from ..core.security import (
    hash_password,
    verify_password,
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    refresh_token_expiry,
)
from datetime import datetime, timezone


class AuthService:
    """Service for authentication operations"""
    
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.refresh_repo = RefreshTokenRepository(db)

    async def _create_refresh_token_for_user(self, user_id: str) -> str:
        token = generate_refresh_token()
        token_hash = hash_refresh_token(token)
        expires_at = refresh_token_expiry()
        from ..models.refresh_token import RefreshToken as RT

        rt = RT(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        await self.refresh_repo.create(rt)
        return token

    async def refresh(self, refresh_token: str) -> Tuple[User, str, str]:
        """Refresh access token using server-stored refresh token (rotates refresh token)."""
        token_hash = hash_refresh_token(refresh_token)
        rt = await self.refresh_repo.get_by_hash(token_hash)
        if not rt or rt.revoked or rt.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

        user = await self.user_repo.get_by_id(rt.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        # Revoke the used token and rotate
        await self.refresh_repo.revoke(rt.id)
        new_refresh = await self._create_refresh_token_for_user(user.id)
        access = create_access_token({"sub": user.id, "email": user.email})
        return user, access, new_refresh

    async def revoke_refresh_token(self, refresh_token: str) -> bool:
        token_hash = hash_refresh_token(refresh_token)
        rt = await self.refresh_repo.get_by_hash(token_hash)
        if not rt:
            return False
        return await self.refresh_repo.revoke(rt.id)
    
    async def register(self, data: UserRegister) -> Tuple[User, str]:
        """Register a new user"""
        # Check if email exists
        if await self.user_repo.exists_by_email(data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )
        
        # Create user
        user = User(
            email=data.email.lower(),
            hashed_password=hash_password(data.password),
            name=data.name,
            language_preference=data.language_preference,
            role=UserRole.USER,
            plan_type=PlanType.FREE,
        )
        
        user = await self.user_repo.create(user)
        
        # Generate token
        token = create_access_token({"sub": user.id, "email": user.email})
        
        return user, token
    
    async def login(self, data: UserLogin) -> Tuple[User, str]:
        """Login with email and password"""
        user = await self.user_repo.get_by_email(data.email)
        
        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is disabled",
            )
        
        token = create_access_token({"sub": user.id, "email": user.email})
        
        return user, token
    
    async def update_user(self, user_id: str, update_data: dict) -> User:
        """Update user information"""
        user = await self.user_repo.update(user_id, update_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

