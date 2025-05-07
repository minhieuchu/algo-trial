from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt, ExpiredSignatureError
from typing import Annotated, Optional
from passlib.context import CryptContext

from repositories.user_repository import user_repository
from schemas.user import User
from sql_db.session import get_db

ACCESS_TOKEN_EXPIRE_MINUTES = 24 * 60
ALGORITHM = "HS256"
SECRET_KEY = "efbc950033ce761c6770fbd388549cc5a61edacefe6034e522dbaa329e3129d8"

password_context = CryptContext(schemes=["bcrypt"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")


def create_access_token(data: dict, expire_time: timedelta | None = None) -> str:
    data_copied = data.copy()
    if expire_time:
        expire = datetime.utcnow() + expire_time
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    data_copied.update({"exp": expire})
    encoded_jwt = jwt.encode(data_copied, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def create_refresh_token(data: dict, expire_time: timedelta | None = None) -> str:
    data_copied = data.copy()
    if expire_time:
        expire = datetime.utcnow() + expire_time
    else:
        expire = datetime.utcnow() + timedelta(days=7)
    data_copied.update({"exp": expire, "scope": "refresh_token"})
    encoded_jwt = jwt.encode(data_copied, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_hash_password(plain_password: str) -> str:
    return password_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)


def get_user_by_email(email: str) -> Optional[User]:
    with get_db() as db:
        _, user = user_repository.get_user_by_email(db, email)
    return user


def get_authenticated_user(email: str, plain_password: str) -> User:
    user = get_user_by_email(email)
    if not user:
        raise Exception("User does not exist")
    if not verify_password(plain_password, user.password):
        raise Exception("Password is not correct")
    return user


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> Optional[User]:
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token_payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = token_payload.get("sub")
        if email is None:
            raise credential_exception
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError:
        raise credential_exception

    user = get_user_by_email(email)
    if user is None:
        raise credential_exception

    return user


def get_user_and_validate_token(token: str = Depends(oauth2_scheme)) -> Optional[User]:
    return get_current_user(token)


AuthenticatedUser = Depends(get_current_user)
