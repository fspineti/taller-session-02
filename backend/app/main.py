from fastapi import FastAPI, HTTPException, status
from jose import JWTError
from pydantic import BaseModel

from app.auth import (
    ACCESS_TOKEN_EXPIRE_SECONDS,
    authenticate_user,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)

app = FastAPI(title="JWT Auth Service", version="0.1.0")


# ── Request / Response models ──────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_SECONDS


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_SECONDS


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.post(
    "/auth/login",
    response_model=TokenResponse,
    summary="Authenticate and obtain JWT tokens",
)
def login(body: LoginRequest):
    """
    Accepts **username** and **password**.  
    Returns an *access token* (valid for 300 s) and a *refresh token*.
    """
    user = authenticate_user(body.username, body.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token=create_access_token(user["username"]),
        refresh_token=create_refresh_token(user["username"]),
    )


@app.post(
    "/auth/refresh",
    response_model=AccessTokenResponse,
    summary="Refresh the access token",
)
def refresh(body: RefreshRequest):
    """
    Accepts a valid **refresh token** and returns a new *access token*.
    """
    try:
        username = decode_refresh_token(body.refresh_token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return AccessTokenResponse(access_token=create_access_token(username))


@app.get("/health", summary="Health check")
def health():
    return {"status": "ok"}
