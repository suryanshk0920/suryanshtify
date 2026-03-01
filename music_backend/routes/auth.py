"""
Authentication routes
"""
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from services.auth_service import register_user, login_user, refresh_session, get_user_profile, update_user_profile
from middleware.auth_middleware import security, get_current_user
from logger import logger

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    display_name: str
    role: str = "listener"  # Default to listener


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UpdateProfileRequest(BaseModel):
    display_name: str


@router.post("/register")
async def register(request: RegisterRequest):
    """
    Register a new user
    
    - **email**: User email
    - **password**: User password (min 6 characters)
    - **display_name**: Display name
    - **role**: User role (admin or listener) - default: listener
    """
    try:
        # Validate password length
        if len(request.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters"
            )
        
        # Validate role
        if request.role not in ["admin", "listener"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role must be 'admin' or 'listener'"
            )
        
        result = await register_user(
            email=request.email,
            password=request.password,
            display_name=request.display_name,
            role=request.role
        )
        
        logger.info(f"User registered: {request.email}")
        return {
            "message": "User registered successfully",
            "user": result["user"],
            "session": result["session"]
        }
        
    except Exception as e:
        logger.error(f"Registration failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login")
async def login(request: LoginRequest):
    """
    Login with email and password
    
    - **email**: User email
    - **password**: User password
    """
    try:
        result = await login_user(
            email=request.email,
            password=request.password
        )
        
        logger.info(f"User logged in: {request.email}")
        return {
            "message": "Login successful",
            "user": result["user"],
            "session": result["session"]
        }
        
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


@router.post("/refresh")
async def refresh(request: RefreshRequest):
    """
    Refresh access token using refresh token
    
    - **refresh_token**: Refresh token from login/register
    """
    try:
        result = await refresh_session(request.refresh_token)
        
        return {
            "message": "Token refreshed successfully",
            "session": result
        }
        
    except Exception as e:
        logger.error(f"Token refresh failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )


@router.get("/me")
async def get_me(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Get current user profile
    
    Requires: Bearer token in Authorization header
    """
    try:
        user = await get_current_user(credentials)
        profile = await get_user_profile(user["id"])
        
        return {
            "user": {
                "id": user["id"],
                "email": user["email"],
                "display_name": profile.get("display_name"),
                "role": profile.get("role"),
                "created_at": profile.get("created_at")
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch user profile"
        )


@router.put("/profile")
async def update_profile(
    request: UpdateProfileRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Update user profile
    
    - **display_name**: New display name
    
    Requires: Bearer token in Authorization header
    """
    try:
        user = await get_current_user(credentials)
        
        updated_profile = await update_user_profile(
            user_id=user["id"],
            display_name=request.display_name
        )
        
        return {
            "message": "Profile updated successfully",
            "profile": updated_profile
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )
