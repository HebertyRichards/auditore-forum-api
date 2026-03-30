from fastapi import Depends, HTTPException, status, Request, Response
import os
from fastapi.security import OAuth2PasswordBearer
from schemas.auth_schemas import UserCurrent
from typing import Optional
from helpers.exceptions import AppException
from services.auth_service import AuthService
import re
import unicodedata
import time

def generate_slug(text: str) -> str:
    normalized_text = (
        unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("utf-8")
    )
    slug_base = re.sub(r"[^\w\s-]", "", normalized_text).strip().lower()
    slug_base = re.sub(r"[-\s]+", "-", slug_base)
    return f"{slug_base}-{int(time.time() * 1000)}"


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

async def get_current_token(
    request: Request,
    token_from_header: Optional[str] = Depends(oauth2_scheme),
) -> str:
    access_token = token_from_header
    if not access_token:
        access_token = request.cookies.get("sb-access-token")
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação não fornecido.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return access_token


async def get_current_user(
    access_token: str = Depends(get_current_token),
    auth_service: AuthService = Depends(),
) -> UserCurrent:
    try:
        user_data = await auth_service.get_user_by_token(access_token)
        return UserCurrent(**user_data)
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_for_delete(
    current_user: UserCurrent = Depends(get_current_user),
) -> UserCurrent:
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não autenticado para operação de exclusão de conta.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user


IS_PRODUCTION = os.environ.get("NODE_ENV") == "production"
ONE_HOUR = 3600


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: Optional[str],
    access_expiry: int,
    refresh_expiry: int,
):
    response.set_cookie(
        key="sb-access-token",
        value=access_token,
        max_age=access_expiry,
        httponly=True,
        secure=IS_PRODUCTION,
        samesite="none" if IS_PRODUCTION else "lax",
    )
    if refresh_token:
        response.set_cookie(
            key="sb-refresh-token",
            value=refresh_token,
            max_age=refresh_expiry,
            httponly=True,
            secure=IS_PRODUCTION,
            samesite="none" if IS_PRODUCTION else "lax",
        )
    else:
        response.delete_cookie("sb-refresh-token")


def clear_auth_cookies(response: Response):
    response.delete_cookie("sb-access-token")
    response.delete_cookie("sb-refresh-token")


async def get_session(
    request: Request,
    response: Response,
    auth_service: AuthService = Depends(),
):
    access_token = request.cookies.get("sb-access-token")
    refresh_token = request.cookies.get("sb-refresh-token")

    if access_token:
        try:
            return await auth_service.get_user_by_token(access_token)
        except AppException:
            pass

    if refresh_token:
        try:
            refreshed_data = await auth_service.refresh_user_token(refresh_token)
            new_access_token = refreshed_data["new_access_token"]
            refreshed_user = await auth_service.get_user_by_token(new_access_token)
            set_auth_cookies(response, new_access_token, None, ONE_HOUR, 0)
            return refreshed_user
        except AppException:
            clear_auth_cookies(response)
            return None
    return None


async def get_required_user(
    request: Request,
    response: Response,
    auth_service: AuthService = Depends(),
) -> dict:
    user = await get_session(request, response, auth_service)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado ou sessão inválida.",
        )
    return user

