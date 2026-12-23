from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import ApiError
from app.models import User
from app.security import create_token, hash_password, verify_password

router = APIRouter(prefix="/users", tags=["users"])


class SignupIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=72)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    name: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post(
    "/signup",
    status_code=201,
    response_model=UserOut,
    summary="Create an account",
    description="Creates a user. Returns 409 EMAIL_TAKEN if the email is already registered.",
)
def signup(body: SignupIn, db: Session = Depends(get_db)) -> User:
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise ApiError(409, "EMAIL_TAKEN", "An account with this email already exists.")
    user = User(email=email, name=body.name, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    return user


@router.post(
    "/login",
    response_model=TokenOut,
    summary="Log in",
    description="Returns a JWT. Returns 401 INVALID_CREDENTIALS for a wrong email or password.",
)
def login(body: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if user is None or not verify_password(body.password, user.password_hash):
        raise ApiError(401, "INVALID_CREDENTIALS", "Wrong email or password.")
    return TokenOut(access_token=create_token(user.id))


@router.get(
    "/me",
    response_model=UserOut,
    summary="Current user",
    description="Returns the user identified by the X-User-Id header that the gateway sets.",
)
def me(x_user_id: int | None = Header(default=None), db: Session = Depends(get_db)) -> User:
    if x_user_id is None:
        raise ApiError(401, "UNAUTHORIZED", "Missing X-User-Id header.")
    user = db.get(User, x_user_id)
    if user is None:
        raise ApiError(404, "USER_NOT_FOUND", "User not found.")
    return user
