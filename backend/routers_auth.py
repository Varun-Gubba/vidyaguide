from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from supabase_client import get_supabase


router = APIRouter(prefix="/auth", tags=["auth"])


class SignUpRequest(BaseModel):
    email: str
    password: str
    full_name: str | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/signup", response_model=AuthResponse)
def signup(payload: SignUpRequest):
    supabase = get_supabase()

    auth_res = supabase.auth.sign_up(
        {
            "email": payload.email,
            "password": payload.password,
            "data": {"full_name": payload.full_name},
        }
    )

    if not auth_res or not auth_res.session or not auth_res.session.access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to sign up user.",
        )

    return AuthResponse(access_token=auth_res.session.access_token)


class SignInRequest(BaseModel):
    email: str
    password: str


@router.post("/signin", response_model=AuthResponse)
def signin(payload: SignInRequest):
    supabase = get_supabase()

    auth_res = supabase.auth.sign_in_with_password(
        {"email": payload.email, "password": payload.password}
    )

    if not auth_res or not auth_res.session or not auth_res.session.access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    return AuthResponse(access_token=auth_res.session.access_token)

