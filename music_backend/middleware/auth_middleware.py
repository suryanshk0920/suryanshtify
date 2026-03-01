"""
Authentication middleware for FastAPI
"""
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.auth_service import verify_token
from typing import Optional

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials) -> dict:
    """
    Get current user from JWT token
    
    Args:
        credentials: HTTP Authorization credentials
    
    Returns:
        User data
    
    Raises:
        HTTPException: If token is invalid
    """
    token = credentials.credentials
    user = await verify_token(token)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def require_admin(credentials: HTTPAuthorizationCredentials) -> dict:
    """
    Require admin role
    
    Args:
        credentials: HTTP Authorization credentials
    
    Returns:
        User data if admin
    
    Raises:
        HTTPException: If not admin
    """
    user = await get_current_user(credentials)
    
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return user


async def get_optional_user(request: Request) -> Optional[dict]:
    """
    Get user from token if present, otherwise return None
    Used for endpoints that work with or without auth
    
    Args:
        request: FastAPI request
    
    Returns:
        User data or None
    """
    auth_header = request.headers.get("Authorization")
    
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    
    token = auth_header.replace("Bearer ", "")
    user = await verify_token(token)
    
    return user
