from typing import Annotated
from datetime import timedelta

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from config import settings
from database import get_db
import models
from auth import CurrentUser, create_access_token, hash_password, verify_password
from schemas import UserCreate, UserResponse, Token

router = APIRouter()

@router.post('', response_model=UserResponse)
def create_user(user: UserCreate, db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.username == user.username))
    user_exist = result.scalars().first()

    if user_exist:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='User Already Exist')

    result = db.execute(select(models.User).where(models.User.email == user.email))
    email_exist = result.scalars().first()

    if email_exist:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Email Already Exist')

    new_user = models.User(
        email = user.email,
        username = user.username,
        full_name = user.full_name,
        password = hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post('/token')
def login_for_access_token(formData: Annotated[OAuth2PasswordRequestForm, Depends()], db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.email == formData.username))
    user = result.scalars().first()

    if not user or not verify_password(formData.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expire token', headers={'WWW-Authenticate':'Bearer'})

    token_expire = timedelta(minutes=settings.token_expire_minutes)

    access_token = create_access_token({'sub':str(user.id)}, token_expire)

    return Token(access_token=access_token, token_type='Bearer')


@router.get('/me', response_model=UserResponse)
def get_current_user(current_user: CurrentUser):
    return current_user
