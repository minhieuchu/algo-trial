from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm

from schemas.user import User
from security import (
    get_authenticated_user,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    create_refresh_token,
    get_user_and_validate_token, AuthenticatedUser,
)
from schemas.token import RefreshTokenRequest, TokenResponse


class AuthRouter:
    def __init__(self):
        self.route = APIRouter(prefix="/auth")
        self.route.add_api_route(
            path="/login",
            endpoint=self.login,
            methods=["POST"],
            response_model=TokenResponse,
        )
        self.route.add_api_route(
            path="/refresh-token",
            endpoint=self.refresh_access_token,
            methods=["POST"],
            response_model=TokenResponse,
        )
        self.route.add_api_route(
            path="/me",
            endpoint=self.get_user_info,
            methods=["GET"],
            dependencies=[AuthenticatedUser],
            response_model=User,
        )

    @staticmethod
    def login(login_form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> TokenResponse:
        try:
            authenticated_user = get_authenticated_user(
                email=login_form.username.strip(), plain_password=login_form.password
            )
        except:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token_expire_time = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": authenticated_user.email}, expire_time=access_token_expire_time
        )
        refresh_token = create_refresh_token(data={"sub": authenticated_user.email})

        return TokenResponse(access_token=access_token, refresh_token=refresh_token, token_type="bearer")

    @staticmethod
    def refresh_access_token(refresh_token: RefreshTokenRequest) -> TokenResponse:
        user = get_user_and_validate_token(token=refresh_token.refresh_token)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        new_access_token = create_access_token(data={"sub": user.email})

        return TokenResponse(access_token=new_access_token, refresh_token=refresh_token.refresh_token,
                             token_type="bearer")

    @staticmethod
    def get_user_info(user: Annotated[User, Depends(get_user_and_validate_token)]) -> User:
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user
