"""Login and registration routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.auth import (
    AuthConfig,
    InvalidCredentials,
    UnknownRole,
    UsernameTaken,
    login,
    parse_user_role,
    register_user,
)
from backend.auth.login import PasswordLogin
from backend.auth.register import RegisterCredentials
from backend.server.dependencies import (
    get_auth_config,
    get_db_session,
    get_user_store,
    require_user,
)
from backend.server.schemas import (
    CurrentUserRoleResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from backend.storage.user.repository import SqlUserRepository

__all__ = ["issue_token", "register", "current_user_role"]

router = APIRouter()


@router.post("/auth/token", response_model=TokenResponse)
def issue_token(
    body: LoginRequest,
    store: Annotated[SqlUserRepository, Depends(get_user_store)],
    auth_config: Annotated[AuthConfig, Depends(get_auth_config)],
) -> TokenResponse:
    """Exchanges username and password for a JWT.

    :param body: request body payload.
    :param store: user persistence store.
    :param auth_config: the auth config.

    :raises HTTPException: 401 on invalid credentials without WWW-Authenticate;
        403 when the stored role is unknown (no WWW-Authenticate).

    :return: the TokenResponse result.
    """
    try:
        token = login(
            PasswordLogin(username=body.username, password=body.password),
            store,
            auth_config,
        )
    except InvalidCredentials:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
        ) from None
    except UnknownRole:
        raise HTTPException(
            status_code=403,
            detail="Неизвестная роль пользователя",
        ) from None
    return TokenResponse(access_token=token)


@router.post("/auth/register", response_model=TokenResponse)
def register(
    body: RegisterRequest,
    store: Annotated[SqlUserRepository, Depends(get_user_store)],
    auth_config: Annotated[AuthConfig, Depends(get_auth_config)],
    session: Annotated[Session, Depends(get_db_session)],
) -> TokenResponse:
    """Creates a new user and returns a JWT (role ``sales-manager``).

    :param body: request body payload.
    :param store: user persistence store.
    :param auth_config: the auth config.
    :param session: database session.

    :raises HTTPException: 409 when the username is already taken.

    :return: the TokenResponse result.
    """
    try:
        token = register_user(
            RegisterCredentials(username=body.username, password=body.password),
            store,
            auth_config,
        )
    except UsernameTaken:
        raise HTTPException(
            status_code=409,
            detail="Пользователь с таким логином уже существует",
        ) from None
    session.commit()
    return TokenResponse(access_token=token)


@router.get("/auth/me", response_model=CurrentUserRoleResponse)
def current_user_role(
    username: Annotated[str, Depends(require_user)],
    store: Annotated[SqlUserRepository, Depends(get_user_store)],
) -> CurrentUserRoleResponse:
    """Returns the stored role for the authenticated user.

    :param username: username from a valid Bearer JWT.
    :param store: user persistence store.

    :raises HTTPException: 401 when the user no longer exists; 403 when the stored role is unknown.

    :return: the role known to the application.
    """
    user = store.get_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        role = parse_user_role(user.role)
    except UnknownRole:
        raise HTTPException(
            status_code=403,
            detail="Неизвестная роль пользователя",
        ) from None
    return CurrentUserRoleResponse(role=role)
