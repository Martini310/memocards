from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse, RefreshTokenRequest
from ....services.auth_service import AuthService
from ....core.dependencies import get_current_user
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    auth_service = AuthService(db)
    user, token = await auth_service.register(data)
    # create refresh token
    refresh = await auth_service._create_refresh_token_for_user(user.id)
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            plan_type=user.plan_type,
            language_preference=user.language_preference,
            features_enabled=user.features_enabled,
            limits=user.limits,
        ).model_dump(),
        refresh_token=refresh,
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login with email and password"""
    auth_service = AuthService(db)
    user, token = await auth_service.login(data)
    refresh = await auth_service._create_refresh_token_for_user(user.id)
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            plan_type=user.plan_type,
            language_preference=user.language_preference,
            features_enabled=user.features_enabled,
            limits=user.limits,
        ).model_dump(),
        refresh_token=refresh,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(body: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """Refresh access token using a refresh token."""
    auth_service = AuthService(db)
    user, access, new_refresh = await auth_service.refresh(body.refresh_token)
    return TokenResponse(
        access_token=access,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            plan_type=user.plan_type,
            language_preference=user.language_preference,
            features_enabled=user.features_enabled,
            limits=user.limits,
        ).model_dump(),
        refresh_token=new_refresh,
    )


@router.post("/logout")
async def logout(body: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """Revoke a refresh token (logout)."""
    auth_service = AuthService(db)
    ok = await auth_service.revoke_refresh_token(body.refresh_token)
    if not ok:
        return {"message": "Token not found"}
    return {"message": "Logged out"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """Get current user information"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
        plan_type=current_user.plan_type,
        language_preference=current_user.language_preference,
        features_enabled=current_user.features_enabled,
        limits=current_user.limits,
    )


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    name: str = None,
    language_preference: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user information"""
    update_data = {}
    if name:
        update_data["name"] = name
    if language_preference:
        update_data["language_preference"] = language_preference
    
    if not update_data:
        return UserResponse(
            id=current_user.id,
            email=current_user.email,
            name=current_user.name,
            role=current_user.role,
            plan_type=current_user.plan_type,
            language_preference=current_user.language_preference,
            features_enabled=current_user.features_enabled,
            limits=current_user.limits,
        )
    
    auth_service = AuthService(db)
    user = await auth_service.update_user(current_user.id, update_data)
    return UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        plan_type=user.plan_type,
        language_preference=user.language_preference,
        features_enabled=user.features_enabled,
        limits=user.limits,
    )
