"""Login route."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import AuthConfig, InvalidCredentials, UnknownRole, login
from backend.auth.login import PasswordLogin
from backend.server.dependencies import get_auth_config, get_user_store
from backend.server.schemas import LoginRequest, TokenResponse
from backend.storage.user.repository import SqlUserRepository

__all__ = ["issue_token"]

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
