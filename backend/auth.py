from typing import Annotated
from datetime import datetime, timedelta, UTC

from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from database import get_db
import jwt
import models
from config import settings

oauth2_sheme = OAuth2PasswordBearer('/api/users/token')

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)

def create_access_token(data: dict, expire_delta: timedelta | None = None) -> str:
    encode_to = data.copy()

    if not expire_delta:
        expire = datetime.now(UTC) + timedelta(minutes=settings.token_expire_minutes)
    else:
        expire = datetime.now(UTC) + expire_delta

    encode_to.update({'exp':expire})
    encode_jwt = jwt.encode(
        encode_to,
        settings.secret_key.get_secret_value(),
        settings.algorithm,
    )

    return encode_jwt

def verify_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            settings.algorithm,
            options= {'require': ['sub', 'exp']}
        )
    except jwt.InvalidTokenError:
        return None

    return payload.get('sub')

def get_current_user(token: Annotated[str, Depends(oauth2_sheme)], db: Annotated[Session, Depends(get_db)]):

    user_id = verify_access_token(token)

    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expire token', headers={'WWW-Authenticate':'Bearer'})

    try:
        int_user_id = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expire token', headers={'WWW-Authenticate':'Bearer'})

    result = db.execute(select(models.User).where(models.User.id == int_user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expire token', headers={'WWW-Authenticate':'Bearer'})

    return user


CurrentUser = Annotated[models.User, Depends(get_current_user)]
