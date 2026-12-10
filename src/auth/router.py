from datetime import timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError

from src.db.models import SessionDep

from .requests import add_user
from .schemas import Token, TokenType, UserCreate, UserPublic
from .security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    REFRESH_TOKEN_EXPIRE_DAYS,
    SECRET_KEY,
    CurrentUser,
    authenticate_user,
    create_access_token,
    get_password_hash,
    get_user,
)

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserPublic)
async def register_user(user: UserCreate, session: SessionDep):
    try:
        return await add_user(user, get_password_hash(user.password), session)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exist",
        )


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"detail": "Logged out"}


@router.post("/refresh")
async def refresh(
    session: SessionDep,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> Token:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if refresh_token is None:
        raise credentials_exception
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, [ALGORITHM])
    except jwt.exceptions.InvalidTokenError:
        raise credentials_exception
    username = payload.get("sub")
    if username is None or payload.get("type") != TokenType.REFRESH:
        raise credentials_exception
    user = await get_user(username, session)
    if not user:
        raise credentials_exception
    access_token = create_access_token(
        data={"sub": user.username, "type": TokenType.ACCESS},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=access_token, token_type="bearer")


@router.post("/token")
async def login(
    session: SessionDep,
    response: Response,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = await authenticate_user(
        form_data.username,
        form_data.password,
        session,
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.username, "type": TokenType.ACCESS},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_access_token(
        data={"sub": user.username, "type": TokenType.REFRESH},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )

    response.set_cookie(
        key="refresh_token",
        httponly=True,
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        value=refresh_token,
        secure=True,
        samesite="lax",
    )

    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserPublic)
async def me(user: CurrentUser):
    return user
