"""
Authentication service using Supabase Auth REST API
"""
import httpx
from config import SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY
from logger import logger
from typing import Optional, Dict, Any

# Supabase Auth endpoints
AUTH_URL = f"{SUPABASE_URL}/auth/v1"
REST_URL = f"{SUPABASE_URL}/rest/v1"


async def register_user(email: str, password: str, display_name: str, role: str = "listener") -> Dict[str, Any]:
    """
    Register a new user
    
    Args:
        email: User email
        password: User password
        display_name: Display name
        role: User role (admin or listener)
    
    Returns:
        Dict with user data and session
    """
    try:
        logger.info(f"Attempting to register user: {email}")
        logger.info(f"Auth URL: {AUTH_URL}/signup")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Sign up user
            response = await client.post(
                f"{AUTH_URL}/signup",
                json={
                    "email": email,
                    "password": password,
                    "data": {
                        "display_name": display_name,
                        "role": role
                    }
                },
                headers={
                    "apikey": SUPABASE_ANON_KEY,
                    "Content-Type": "application/json"
                }
            )
            
            logger.info(f"Registration response status: {response.status_code}")
            logger.info(f"Registration response: {response.text}")
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"User registered: {email} (role: {role})")
            
            return {
                "user": {
                    "id": data["user"]["id"],
                    "email": data["user"]["email"],
                    "display_name": display_name,
                    "role": role
                },
                "session": {
                    "access_token": data.get("access_token"),
                    "refresh_token": data.get("refresh_token")
                }
            }
            
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP Status Error: {e.response.status_code}")
        logger.error(f"Response body: {e.response.text}")
        error_msg = e.response.json().get("msg", "Registration failed") if e.response.text else "Registration failed"
        raise Exception(error_msg)
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise


async def login_user(email: str, password: str) -> Dict[str, Any]:
    """
    Login user with email and password
    
    Args:
        email: User email
        password: User password
    
    Returns:
        Dict with user data and session tokens
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Sign in
            response = await client.post(
                f"{AUTH_URL}/token?grant_type=password",
                json={
                    "email": email,
                    "password": password
                },
                headers={
                    "apikey": SUPABASE_ANON_KEY,
                    "Content-Type": "application/json"
                }
            )
            
            response.raise_for_status()
            data = response.json()
            user_id = data["user"]["id"]
            
            # Get user profile
            profile_response = await client.get(
                f"{REST_URL}/user_profiles?id=eq.{user_id}&select=*",
                headers={
                    "apikey": SUPABASE_ANON_KEY,
                    "Authorization": f"Bearer {data['access_token']}"
                }
            )
            
            logger.info(f"Profile response status: {profile_response.status_code}")
            logger.info(f"Profile response body: {profile_response.text}")
            
            profile = profile_response.json()[0] if profile_response.status_code == 200 and profile_response.json() else {}
            
            logger.info(f"User logged in: {email}")
            logger.info(f"User role from DB: {profile.get('role', 'listener')}")
            
            return {
                "user": {
                    "id": user_id,
                    "email": data["user"]["email"],
                    "display_name": profile.get("display_name", email.split("@")[0]),
                    "role": profile.get("role", "listener")
                },
                "session": {
                    "access_token": data["access_token"],
                    "refresh_token": data["refresh_token"],
                    "expires_at": data.get("expires_at")
                }
            }
            
    except httpx.HTTPStatusError as e:
        logger.error(f"Login error: {e.response.status_code}")
        raise Exception("Invalid credentials")
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise


async def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify JWT token and return user data
    
    Args:
        token: JWT access token
    
    Returns:
        User data if valid, None otherwise
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get user from token
            response = await client.get(
                f"{AUTH_URL}/user",
                headers={
                    "apikey": SUPABASE_ANON_KEY,
                    "Authorization": f"Bearer {token}"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                user_id = data["id"]
                
                # Get user profile
                profile_response = await client.get(
                    f"{REST_URL}/user_profiles?id=eq.{user_id}&select=*",
                    headers={
                        "apikey": SUPABASE_ANON_KEY,
                        "Authorization": f"Bearer {token}"
                    }
                )
                
                profile = profile_response.json()[0] if profile_response.status_code == 200 and profile_response.json() else {}
                
                return {
                    "id": user_id,
                    "email": data["email"],
                    "display_name": profile.get("display_name", data["email"].split("@")[0]),
                    "role": profile.get("role", "listener")
                }
            return None
        
    except Exception as e:
        logger.error(f"Token verification error: {str(e)}")
        return None


async def refresh_session(refresh_token: str) -> Dict[str, Any]:
    """
    Refresh access token using refresh token
    
    Args:
        refresh_token: Refresh token
    
    Returns:
        New session data
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{AUTH_URL}/token?grant_type=refresh_token",
                json={"refresh_token": refresh_token},
                headers={
                    "apikey": SUPABASE_ANON_KEY,
                    "Content-Type": "application/json"
                }
            )
            
            response.raise_for_status()
            data = response.json()
            return {
                "access_token": data["access_token"],
                "refresh_token": data["refresh_token"],
                "expires_at": data.get("expires_at")
            }
            
    except Exception as e:
        logger.error(f"Session refresh error: {str(e)}")
        raise


async def get_user_profile(user_id: str) -> Optional[Dict[str, Any]]:
    """
    Get user profile by ID
    
    Args:
        user_id: User UUID
    
    Returns:
        User profile data
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{REST_URL}/user_profiles?id=eq.{user_id}&select=*",
                headers={
                    "apikey": SUPABASE_SERVICE_KEY,
                    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
                }
            )
            
            if response.status_code == 200 and response.json():
                return response.json()[0]
            return None
    except Exception as e:
        logger.error(f"Error fetching user profile: {str(e)}")
        return None


async def update_user_profile(user_id: str, display_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Update user profile
    
    Args:
        user_id: User UUID
        display_name: New display name
    
    Returns:
        Updated profile data
    """
    try:
        update_data = {}
        if display_name:
            update_data["display_name"] = display_name
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.patch(
                f"{REST_URL}/user_profiles?id=eq.{user_id}",
                json=update_data,
                headers={
                    "apikey": SUPABASE_SERVICE_KEY,
                    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
                    "Content-Type": "application/json",
                    "Prefer": "return=representation"
                }
            )
            
            response.raise_for_status()
            if response.json():
                logger.info(f"Profile updated for user: {user_id}")
                return response.json()[0]
            else:
                raise Exception("Profile update failed")
        
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}")
        raise
