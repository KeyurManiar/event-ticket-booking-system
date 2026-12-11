from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.models.user import User
from app.repositories.user_repository import (
    create_user,
    get_user_by_email
)
from app.schemas.auth import UserRegister, UserLogin


class DuplicateEmailError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


DUMMY_PASSWORD_HASH = hash_password("dummy-password")


def register_user(db: Session, data: UserRegister) -> User:
    email = data.email.lower()

    if get_user_by_email(db, email):
        raise DuplicateEmailError("Email already registered")

    user = User(
        name=data.name,
        email=email,
        password_hash=hash_password(data.password),
        role="user"
    )

    try:
        create_user(db, user)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise DuplicateEmailError(
                "Email already registered"
            ) from exc

        raise

    return user


def login_user(db: Session, data: UserLogin) -> str:
    user = get_user_by_email(db, data.email.lower())

    stored_hash = (
        user.password_hash if user else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        data.password,
        stored_hash
    )

    if user is None or not password_valid:
        raise InvalidCredentialsError(
            "Invalid email or password"
        )

    return create_access_token(user.id)